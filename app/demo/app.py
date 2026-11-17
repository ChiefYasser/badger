"""FR : Plateforme BADGER GRC, interface d'authentification. Mot de passe puis second facteur TOTP,
     sessions cote serveur, jeton anti-CSRF, verrouillage apres echecs, journal d'audit complet.
     Bibliotheque standard pour le serveur et la cryptographie, psycopg pour PostgreSQL et segno
     pour le QR code d'enrolement : trois dependances au total, toutes en Python pur, pour garder
     une surface d'attaque minimale a l'etape 4 du pipeline (CTL-K8S-02).
EN : BADGER GRC platform, authentication interface. Password then TOTP second factor, server-side
     sessions, anti-CSRF token, lockout after failures, full audit log. Standard library for the
     server and the cryptography, psycopg for PostgreSQL and segno for the enrolment QR code: three
     dependencies in total, all pure Python, to keep the attack surface minimal at pipeline stage 4.
"""

import html
import io
import json
import os
import re
import socket
import time
import urllib.parse
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import auth
import db as database

BASE = Path(__file__).resolve().parent
STATIC = BASE / "static"
PORT = int(os.environ.get("PORT", "8080"))
ENVIRONMENT = os.environ.get("BADGER_ENV", "lab")
VERSION = os.environ.get("BADGER_VERSION", "2.0")
CREDS_FILE = Path(os.environ.get("DB_CREDS_FILE", "/vault/secrets/db.json"))
# FR : le marqueur Secure est retire pour un test local en HTTP ; il est actif derriere l'ingress TLS.
# EN : the Secure flag is dropped for a local HTTP test; it is on behind the TLS ingress.
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "1") == "1"
COOKIE_NAME = "badger_session"

CSP = (
    "default-src 'none'; style-src 'self'; script-src 'self'; connect-src 'self'; "
    "img-src 'self' data:; font-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
)

DB = database.Database(database.credentials_reader(CREDS_FILE))

TEMPLATES = {}
ASSETS = {}


def load_assets():
    """FR : Gabarits et fichiers statiques charges une fois : la racine du conteneur est en lecture seule.
    EN : Templates and static files loaded once: the container root filesystem is read-only."""
    # FR : les commentaires du code source expliquent les choix de conception ; ils restent dans le
    #      depot mais ne sont pas envoyes au navigateur, qui n'a pas a connaitre notre raisonnement.
    # EN : source comments explain the design decisions; they stay in the repository but are not sent
    #      to the browser, which has no business knowing our reasoning.
    commentaires = re.compile(r"<!--.*?-->", re.S)
    for name in ("base", "connexion", "authentification", "enrolement", "tableau-de-bord"):
        brut = (STATIC / f"{name}.html").read_text(encoding="utf-8")
        TEMPLATES[name] = commentaires.sub("", brut).lstrip()
    for name, mime in (
        ("app.css", "text/css; charset=utf-8"),
        ("app.js", "application/javascript; charset=utf-8"),
        ("marque.svg", "image/svg+xml"),
    ):
        ASSETS[f"/static/{name}"] = ((STATIC / name).read_bytes(), mime)
    # FR : polices servies localement : aucune requete vers un service tiers (CSP font-src 'self').
    # EN : fonts served locally: no request to a third-party service (CSP font-src 'self').
    for police in sorted((STATIC / "polices").glob("*.woff2")):
        ASSETS[f"/static/polices/{police.name}"] = (police.read_bytes(), "font/woff2")


def render(page, title, **fields):
    """FR : Rend un gabarit dans la coque commune. Toute valeur est echappee par defaut ; les cles
    prefixees par `brut_` sont inserees telles quelles et ne viennent jamais de l'utilisateur.
    EN : Renders a template inside the shared shell. Every value is escaped by default; keys prefixed
    with `brut_` are inserted as-is and never come from user input."""
    body = TEMPLATES[page]
    for key, value in fields.items():
        token = "{{" + key + "}}"
        safe = str(value) if key.startswith("brut_") else html.escape(str(value), quote=True)
        body = body.replace(token, safe)
    shell = TEMPLATES["base"]
    return (
        shell.replace("{{titre}}", html.escape(title))
        .replace("{{contenu}}", body)
        .replace("{{environnement}}", html.escape(ENVIRONMENT))
        .replace("{{version}}", html.escape(VERSION))
    ).encode("utf-8")


def qr_svg(uri):
    """FR : QR code en SVG inline pour l'enrolement. Aucune requete reseau, le conteneur n'a pas de
    sortie Internet. Le redacteur SVG de segno ecrit des octets : le tampon doit etre binaire.
    En cas d'echec, la saisie manuelle du secret reste possible, mais l'incident est journalise :
    une exception avalee en silence masque exactement ce genre de defaut.
    EN : Inline SVG QR code for enrolment. No network request, the container has no Internet egress.
    segno's SVG writer emits bytes, so the buffer must be binary. On failure, manual entry of the
    secret still works, but the incident is logged: a silently swallowed exception hides precisely
    this kind of defect."""
    try:
        import segno

        buffer = io.BytesIO()
        segno.make(uri, error="m").save(
            buffer, kind="svg", scale=5, dark="#0E1116", light="#FFFFFF", xmldecl=False, svgclass=None
        )
        return buffer.getvalue().decode("utf-8")
    except Exception as exc:  # noqa: BLE001 - FR : repli sur la saisie manuelle / EN : fall back to manual entry
        print(json.dumps({"incident": "qr_indisponible", "cause": type(exc).__name__}), flush=True)
        return ""


class Handler(BaseHTTPRequestHandler):
    server_version = "badger-grc/2.0"
    protocol_version = "HTTP/1.1"

    # ------------------------------------------------------------------ utilitaires

    @property
    def client_ip(self):
        forwarded = self.headers.get("X-Forwarded-For", "")
        return forwarded.split(",")[0].strip() if forwarded else self.client_address[0]

    def cookie_token(self):
        raw = self.headers.get("Cookie")
        if not raw:
            return None
        jar = cookies.SimpleCookie()
        try:
            jar.load(raw)
        except cookies.CookieError:
            return None
        morsel = jar.get(COOKIE_NAME)
        return morsel.value if morsel else None

    def session(self):
        token = self.cookie_token()
        if not token:
            return None, None
        try:
            record = DB.session_by_fingerprint(auth.token_fingerprint(token))
        except Exception:  # noqa: BLE001
            return None, None
        return token, record

    def form(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0 or length > 8192:
            return {}
        raw = self.rfile.read(length).decode("utf-8", "replace")
        return {k: v[0] for k, v in urllib.parse.parse_qs(raw).items()}

    def send_page(self, status, body, cookie=None, clear_cookie=False):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.security_headers()
        if cookie:
            attrs = f"{COOKIE_NAME}={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age={auth.SESSION_TTL}"
            self.send_header("Set-Cookie", attrs + ("; Secure" if COOKIE_SECURE else ""))
        if clear_cookie:
            self.send_header("Set-Cookie", f"{COOKIE_NAME}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0")
        self.end_headers()
        self.wfile.write(body)

    def security_headers(self):
        self.send_header("Content-Security-Policy", CSP)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if COOKIE_SECURE:
            self.send_header("Strict-Transport-Security", "max-age=63072000; includeSubDomains")

    def redirect(self, location, cookie=None, clear_cookie=False):
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.security_headers()
        if cookie:
            attrs = f"{COOKIE_NAME}={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age={auth.SESSION_TTL}"
            self.send_header("Set-Cookie", attrs + ("; Secure" if COOKIE_SECURE else ""))
        if clear_cookie:
            self.send_header("Set-Cookie", f"{COOKIE_NAME}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0")
        self.end_headers()

    def json_out(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.security_headers()
        self.end_headers()
        self.wfile.write(body)

    # ------------------------------------------------------------------ GET

    def do_GET(self):
        route = urllib.parse.urlparse(self.path).path
        if route == "/health":
            return self.json_out(200, {"status": "ok", "version": VERSION})
        if route in ASSETS:
            body, mime = ASSETS[route]
            self.send_response(200)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(body)))
            self.security_headers()
            self.end_headers()
            return self.wfile.write(body)

        token, session = self.session()
        if route == "/":
            if session and session["etape"] == "authentifie":
                return self.redirect("/tableau-de-bord")
            return self.redirect("/connexion")
        if route == "/connexion":
            if session and session["etape"] == "authentifie":
                return self.redirect("/tableau-de-bord")
            return self.page_connexion()
        if route == "/authentification":
            return self.page_authentification(session)
        if route == "/enrolement":
            return self.page_enrolement(session)
        if route == "/tableau-de-bord":
            return self.page_tableau(session)
        return self.send_page(404, render("connexion", "Introuvable", message="Page introuvable", classe="erreur", csrf=""))

    # ------------------------------------------------------------------ POST

    def do_POST(self):
        route = urllib.parse.urlparse(self.path).path
        fields = self.form()
        token, session = self.session()

        # FR : tout POST authentifie exige un jeton anti-CSRF correspondant a la session.
        # EN : every authenticated POST requires an anti-CSRF token matching the session.
        if session and not auth.constant_time_equals(session.get("csrf"), fields.get("csrf")):
            DB.log("csrf_invalide", "echec", adresse_ip=self.client_ip)
            return self.redirect("/connexion", clear_cookie=True)

        if route == "/connexion":
            return self.post_connexion(fields)
        if route == "/authentification":
            return self.post_authentification(session, token, fields)
        if route == "/enrolement":
            return self.post_enrolement(session, token, fields)
        if route == "/deconnexion":
            if token:
                DB.delete_session(auth.token_fingerprint(token))
                DB.log("deconnexion", "succes", adresse_ip=self.client_ip)
            return self.redirect("/connexion", clear_cookie=True)
        return self.redirect("/connexion")

    # ------------------------------------------------------------------ pages

    def page_connexion(self, message="", classe=""):
        return self.send_page(200, render("connexion", "Connexion", message=message, classe=classe, csrf=""))

    def page_authentification(self, session, message="", classe=""):
        if not session or session["etape"] != "mfa_attente":
            return self.redirect("/connexion")
        user = DB.user_by_id(session["utilisateur_id"])
        if not user["totp_actif"]:
            return self.redirect("/enrolement")
        return self.send_page(
            200,
            render(
                "authentification",
                "Second facteur",
                message=message,
                classe=classe,
                csrf=session["csrf"],
                courriel=user["courriel"],
            ),
        )

    def page_enrolement(self, session, message="", classe=""):
        if not session or session["etape"] != "mfa_attente":
            return self.redirect("/connexion")
        user = DB.user_by_id(session["utilisateur_id"])
        if user["totp_actif"]:
            return self.redirect("/authentification")
        record = DB.user_by_email(user["courriel"])
        secret = record["totp_secret"]
        if not secret:
            secret = auth.new_totp_secret()
            DB.set_totp_secret(user["id"], secret)
        uri = auth.provisioning_uri(secret, user["courriel"])
        # FR : groupes de quatre, quatre par ligne : un secret de 32 caracteres se relit sans erreur.
        # EN : groups of four, four per line: a 32-character secret can be read back without error.
        blocs = [secret[i : i + 4] for i in range(0, len(secret), 4)]
        groupes = "\n".join(" ".join(blocs[i : i + 4]) for i in range(0, len(blocs), 4))
        return self.send_page(
            200,
            render(
                "enrolement",
                "Enrolement du second facteur",
                message=message,
                classe=classe,
                csrf=session["csrf"],
                courriel=user["courriel"],
                secret=groupes,
                brut_qr=qr_svg(uri),
            ),
        )

    def page_tableau(self, session):
        if not session or session["etape"] != "authentifie":
            return self.redirect("/connexion")
        user = DB.user_by_id(session["utilisateur_id"])
        try:
            compte_sql = DB.current_user()
        except Exception:  # noqa: BLE001
            compte_sql = "indisponible"
        try:
            age = int(time.time() - CREDS_FILE.stat().st_mtime)
            bail = f"{age // 60} min"
        except OSError:
            bail = "hors Vault"
        evenements = "".join(
            '<tr><td class="mono">{}</td><td>{}</td><td><span class="pastille {}">{}</span></td></tr>'.format(
                html.escape(e["horodatage"]),
                html.escape(e["evenement"].replace("_", " ")),
                "ok" if e["resultat"] == "succes" else "ko",
                html.escape(e["resultat"]),
            )
            for e in DB.recent_events()
        )
        return self.send_page(
            200,
            render(
                "tableau-de-bord",
                "Tableau de bord",
                csrf=session["csrf"],
                nom=user["nom_complet"],
                courriel=user["courriel"],
                role=user["role"],
                compte_sql=compte_sql,
                bail=bail,
                instance=socket.gethostname(),
                brut_evenements=evenements,
            ),
        )

    # ------------------------------------------------------------------ traitements

    def post_connexion(self, fields):
        courriel = (fields.get("courriel") or "").strip()[:254]
        mot_de_passe = fields.get("mot_de_passe") or ""
        ip = self.client_ip
        # FR : message unique quel que soit le motif : pas d'enumeration de comptes.
        # EN : single message whatever the reason: no account enumeration.
        refus = "Identifiants invalides."

        try:
            user = DB.user_by_email(courriel)
        except Exception:  # noqa: BLE001
            return self.page_connexion("Service indisponible, reessayez.", "erreur")

        if user is None:
            # FR : calcul factice pour que la reponse dure aussi longtemps qu'un compte existant.
            # EN : dummy computation so the response takes as long as for an existing account.
            auth.verify_password(mot_de_passe, auth.hash_password("comparaison-a-temps-constant"))
            DB.log("mot_de_passe_invalide", "echec", courriel=courriel, adresse_ip=ip, detail="compte inconnu")
            return self.page_connexion(refus, "erreur")

        if user["verrouille_jusqu_a"] and user["verrouille_jusqu_a"].timestamp() > time.time():
            DB.log("compte_verrouille", "echec", courriel=courriel, adresse_ip=ip)
            return self.page_connexion(
                "Compte verrouille apres plusieurs echecs. Reessayez dans quinze minutes.", "erreur"
            )

        if not auth.verify_password(mot_de_passe, user["mot_de_passe"]):
            echecs, verrou = DB.register_failure(user["id"], auth.MAX_FAILURES, auth.LOCKOUT_SECONDS)
            DB.log("mot_de_passe_invalide", "echec", courriel=courriel, adresse_ip=ip, detail=f"echec {echecs}")
            if verrou:
                DB.log("verrouillage", "echec", courriel=courriel, adresse_ip=ip)
                return self.page_connexion(
                    "Compte verrouille apres plusieurs echecs. Reessayez dans quinze minutes.", "erreur"
                )
            return self.page_connexion(refus, "erreur")

        # FR : mot de passe correct : on ouvre un ticket MFA, pas encore une session authentifiee.
        # EN : password accepted: open an MFA ticket, not yet an authenticated session.
        token = auth.new_token()
        csrf = auth.new_token(16)
        DB.create_session(auth.token_fingerprint(token), user["id"], "mfa_attente", csrf, auth.MFA_TICKET_TTL, ip)
        DB.log("mot_de_passe_valide", "succes", courriel=courriel, adresse_ip=ip, detail="second facteur attendu")
        return self.redirect("/authentification" if user["totp_actif"] else "/enrolement", cookie=token)

    def post_authentification(self, session, token, fields):
        if not session or session["etape"] != "mfa_attente":
            return self.redirect("/connexion")
        user = DB.user_by_email(DB.user_by_id(session["utilisateur_id"])["courriel"])
        ip = self.client_ip
        step = auth.verify_totp(user["totp_secret"], fields.get("code"))

        if step is None:
            echecs, verrou = DB.register_failure(user["id"], auth.MAX_FAILURES, auth.LOCKOUT_SECONDS)
            DB.log("mfa_invalide", "echec", courriel=user["courriel"], adresse_ip=ip, detail=f"echec {echecs}")
            if verrou:
                DB.delete_session(auth.token_fingerprint(token))
                return self.redirect("/connexion", clear_cookie=True)
            return self.page_authentification(session, "Code incorrect ou expire.", "erreur")

        # FR : anti-rejeu : un code deja consomme ne vaut plus, meme dans sa fenetre de validite.
        # EN : replay protection: a consumed code is no longer valid, even inside its window.
        if user["totp_dernier_pas"] is not None and step <= user["totp_dernier_pas"]:
            DB.log("mfa_rejeu", "echec", courriel=user["courriel"], adresse_ip=ip, detail="code deja utilise")
            return self.page_authentification(session, "Ce code a deja ete utilise. Attendez le suivant.", "erreur")

        DB.record_totp_step(user["id"], step)
        DB.clear_failures(user["id"])
        DB.promote_session(auth.token_fingerprint(token), auth.SESSION_TTL)
        DB.log("connexion_reussie", "succes", courriel=user["courriel"], adresse_ip=ip, detail="mot de passe + TOTP")
        return self.redirect("/tableau-de-bord")

    def post_enrolement(self, session, token, fields):
        if not session or session["etape"] != "mfa_attente":
            return self.redirect("/connexion")
        user = DB.user_by_email(DB.user_by_id(session["utilisateur_id"])["courriel"])
        ip = self.client_ip
        step = auth.verify_totp(user["totp_secret"], fields.get("code"))
        if step is None:
            DB.log("enrolement_mfa", "echec", courriel=user["courriel"], adresse_ip=ip)
            return self.page_enrolement(session, "Code incorrect. Verifiez l'heure de votre telephone.", "erreur")
        DB.activate_totp(user["id"], step)
        DB.clear_failures(user["id"])
        DB.promote_session(auth.token_fingerprint(token), auth.SESSION_TTL)
        DB.log("enrolement_mfa", "succes", courriel=user["courriel"], adresse_ip=ip, detail="second facteur actif")
        return self.redirect("/tableau-de-bord")

    def log_message(self, fmt, *args):
        # FR : journal JSON sur stdout, collecte par Alloy vers Loki. / EN : JSON log on stdout, shipped to Loki.
        print(json.dumps({"client": self.client_ip, "requete": fmt % args}), flush=True)


def bootstrap():
    """FR : Schema et compte de demonstration. Le mot de passe initial vient de l'environnement :
    aucun identifiant en dur dans l'image (CTL-SEC-01).
    EN : Schema and demonstration account. The initial password comes from the environment: no
    hard-coded credential in the image (CTL-SEC-01)."""
    load_assets()
    DB.initialise()
    DB.purge_sessions()
    courriel = os.environ.get("BADGER_ADMIN_EMAIL")
    mot_de_passe = os.environ.get("BADGER_ADMIN_PASSWORD")
    if courriel and mot_de_passe:
        created = DB.create_user(
            courriel,
            os.environ.get("BADGER_ADMIN_NAME", "Administrateur BADGER"),
            auth.hash_password(mot_de_passe),
            role="rssi",
        )
        if created:
            print(json.dumps({"amorcage": "compte cree", "courriel": courriel}), flush=True)


if __name__ == "__main__":
    bootstrap()
    print(json.dumps({"service": "badger-grc", "port": PORT, "environnement": ENVIRONMENT}), flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
