#!/usr/bin/env python3
"""FR : Genere le schema de la chaine d'authentification en SVG, puis en PNG via Chrome sans interface.
     Une vue repond a une seule question : comment un identifiant devient-il une session authentifiee ?
     Le contenu technique est declare dans PARTICIPANTS et ECHANGES, la mise en forme vit dans les
     constantes de style : modifier l'un ne touche pas l'autre.
EN : Generates the authentication chain diagram as SVG, then PNG through headless Chrome. One view
     answers one question: how does a credential become an authenticated session? Technical content is
     declared in PARTICIPANTS and ECHANGES, styling lives in the style constants: changing one does
     not touch the other.

Usage : python3 docs/schema-authentification.py
"""

import html
import os
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
SVG = ICI / "architecture-authentification.svg"
PNG = ICI / "architecture-authentification.png"

# ---------------------------------------------------------------- contenu technique

PARTICIPANTS = [
    ("Navigateur", "poste de l'auditeur"),
    ("Plateforme BADGER", "conteneur non privilegie"),
    ("PostgreSQL", "srv-db, zone restreinte"),
    ("Application TOTP", "telephone de l'auditeur"),
]

# (depart, arrivee, numero, libelle, detail, nature)
# nature : demande | reponse | interne | refus
ECHANGES = [
    (0, 1, "1", "GET /connexion", "page servie, en-tetes CSP et HSTS", "demande"),
    (0, 1, "2", "POST courriel + mot de passe", "corps limite a 8 Kio", "demande"),
    (1, 2, "3", "SELECT utilisateur", "requete parametree", "demande"),
    (1, 1, "4", "Verification scrypt", "N=2^14, r=8, p=2, sel unique, temps constant", "interne"),
    (1, 2, "5", "INSERT session, etape mfa_attente", "empreinte SHA-256 du jeton, validite 5 min", "demande"),
    (1, 0, "6", "303 vers /authentification", "cookie HttpOnly, SameSite=Strict, Secure", "reponse"),
    (3, 0, "7", "Code a six chiffres", "hors bande, jamais transmis par le serveur", "demande"),
    (0, 1, "8", "POST code + jeton anti-CSRF", "comparaison a temps constant", "demande"),
    (1, 1, "9", "Verification TOTP et anti-rejeu", "fenetre 30 s, pas deja consomme refuse", "interne"),
    (1, 2, "10", "UPDATE session, etape authentifie", "nouveau bail d'une heure", "demande"),
    (1, 0, "11", "303 vers /tableau-de-bord", "session complete, deux facteurs", "reponse"),
]

REFUS = [
    ("Mot de passe errone", "message unique, aucune enumeration de comptes"),
    ("Cinq echecs", "compte verrouille quinze minutes"),
    ("Code deja consomme", "refuse meme dans sa fenetre de validite"),
    ("Jeton anti-CSRF absent", "session detruite, retour a l'identification"),
]

NOTE_VAULT = (
    "Vault emet un compte PostgreSQL different chaque heure. Aucun identifiant "
    "de base n'existe dans l'image ni dans les manifestes."
)

# ---------------------------------------------------------------- style

L, T = 56, 150            # marges gauche et haute du diagramme
VOIE = 272                # largeur d'une voie
PAS = 62                  # hauteur d'un echange
TETE_H = 62               # hauteur d'un en-tete de voie
LARGEUR = L * 2 + VOIE * len(PARTICIPANTS)
HAUTEUR = T + TETE_H + PAS * len(ECHANGES) + 232

FOND, ENCRE, DOUX = "#FFFFFF", "#17202B", "#5E6978"
TETE, TETE_TEXTE = "#1F2733", "#FFFFFF"
TRAIT, VOIE_PAIRE = "#C9CFD8", "#F6F8FA"
ACCENT, SUCCES, DANGER = "#B07A0C", "#2F7A4C", "#B3382F"
SANS = "'IBM Plex Sans','Segoe UI',system-ui,sans-serif"
MONO = "'IBM Plex Mono',ui-monospace,monospace"

COULEUR = {"demande": ENCRE, "reponse": SUCCES, "interne": ACCENT, "refus": DANGER}


def e(texte):
    return html.escape(str(texte))


def centre_voie(index):
    return L + VOIE * index + VOIE // 2


def construire():
    p = []
    a = p.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGEUR}" height="{HAUTEUR}" '
      f'viewBox="0 0 {LARGEUR} {HAUTEUR}" font-family="{SANS}">')
    a('<defs>'
      f'<marker id="fleche" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
      f'orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="context-stroke"/></marker>'
      '</defs>')
    a(f'<rect width="{LARGEUR}" height="{HAUTEUR}" fill="{FOND}"/>')

    # ---- cartouche de titre
    a(f'<text x="{L}" y="52" font-size="25" font-weight="600" fill="{ENCRE}">'
      'Chaine d\'authentification de la plateforme BADGER GRC</text>')
    a(f'<text x="{L}" y="80" font-size="14.5" fill="{DOUX}">'
      'Question : comment un identifiant devient-il une session authentifiee ?</text>')
    a(f'<text x="{LARGEUR - L}" y="52" font-size="12" fill="{DOUX}" text-anchor="end">'
      'PFA 5IIR EMSI 2026/2027 &#183; LAGRINI et NMAR</text>')
    a(f'<text x="{LARGEUR - L}" y="72" font-size="12" fill="{DOUX}" text-anchor="end" font-family="{MONO}">'
      'vue 1 sur 1 &#183; version 1.0</text>')
    a(f'<line x1="{L}" y1="100" x2="{LARGEUR - L}" y2="100" stroke="{TRAIT}" stroke-width="1"/>')

    # ---- voies
    bas = T + TETE_H + PAS * len(ECHANGES) + 16
    for i, (nom, role) in enumerate(PARTICIPANTS):
        x = L + VOIE * i
        if i % 2 == 1:
            a(f'<rect x="{x}" y="{T + TETE_H}" width="{VOIE}" height="{bas - T - TETE_H}" fill="{VOIE_PAIRE}"/>')
        a(f'<rect x="{x + 10}" y="{T}" width="{VOIE - 20}" height="{TETE_H}" rx="3" fill="{TETE}"/>')
        a(f'<text x="{centre_voie(i)}" y="{T + 26}" font-size="14.5" font-weight="600" '
          f'fill="{TETE_TEXTE}" text-anchor="middle">{e(nom)}</text>')
        a(f'<text x="{centre_voie(i)}" y="{T + 46}" font-size="11.5" fill="#9FACBC" '
          f'text-anchor="middle">{e(role)}</text>')
        a(f'<line x1="{centre_voie(i)}" y1="{T + TETE_H}" x2="{centre_voie(i)}" y2="{bas}" '
          f'stroke="{TRAIT}" stroke-width="1.5" stroke-dasharray="3 5"/>')

    # ---- echanges
    for n, (depart, arrivee, numero, libelle, detail, nature) in enumerate(ECHANGES):
        y = T + TETE_H + PAS * n + 42
        couleur = COULEUR[nature]
        if depart == arrivee:
            # FR : traitement interne : boucle courte sur la voie. / EN : internal step: short self-loop.
            x = centre_voie(depart)
            a(f'<path d="M{x} {y - 12} h 46 a 11 11 0 0 1 0 22 h -46" fill="none" stroke="{couleur}" '
              f'stroke-width="1.6" marker-end="url(#fleche)"/>')
            tx, ancre = x + 62, "start"
        else:
            x1, x2 = centre_voie(depart), centre_voie(arrivee)
            sens = 1 if x2 > x1 else -1
            a(f'<line x1="{x1 + 8 * sens}" y1="{y}" x2="{x2 - 10 * sens}" y2="{y}" stroke="{couleur}" '
              f'stroke-width="1.6" marker-end="url(#fleche)"/>')
            tx, ancre = (x1 + x2) // 2, "middle"

        a(f'<circle cx="{tx if ancre == "start" else tx - 0}" cy="{y - 30}" r="0" fill="none"/>')
        a(f'<text x="{tx}" y="{y - 14}" font-size="13.5" fill="{ENCRE}" text-anchor="{ancre}">'
          f'<tspan font-family="{MONO}" font-size="12" fill="{couleur}" font-weight="600">{e(numero)}.</tspan>'
          f'<tspan dx="7">{e(libelle)}</tspan></text>')
        a(f'<text x="{tx}" y="{y + 20}" font-size="11.5" fill="{DOUX}" text-anchor="{ancre}">{e(detail)}</text>')

    # ---- note Vault
    ny = bas + 26
    # FR : la hauteur suit le texte : une note ne doit jamais etre rognee par son cadre.
    # EN : height follows the text: a note must never be clipped by its own frame.
    mots, ligne, lignes = NOTE_VAULT.split(), "", []
    for mot in mots:
        if len(ligne) + len(mot) > 62:
            lignes.append(ligne)
            ligne = mot
        else:
            ligne = f"{ligne} {mot}".strip()
    lignes.append(ligne)
    hauteur_note = 38 + len(lignes) * 17 + 8
    a(f'<rect x="{L}" y="{ny}" width="{VOIE * 2 + 40}" height="{hauteur_note}" rx="3" fill="#FBF4E4" '
      f'stroke="{ACCENT}" stroke-width="1" stroke-dasharray="4 3"/>')
    a(f'<text x="{L + 16}" y="{ny + 24}" font-size="12" font-weight="600" fill="{ACCENT}" '
      f'letter-spacing="1.4">IDENTIFIANTS DE BASE DE DONNEES</text>')
    for i, texte in enumerate(lignes):
        a(f'<text x="{L + 16}" y="{ny + 44 + i * 17}" font-size="11.5" fill="{ENCRE}">{e(texte)}</text>')

    # ---- cas de refus
    rx = L + VOIE * 2 + 64
    a(f'<text x="{rx}" y="{ny + 24}" font-size="12" font-weight="600" fill="{DANGER}" '
      f'letter-spacing="1.4">REFUS TRAITES</text>')
    for i, (cas, consequence) in enumerate(REFUS):
        y = ny + 44 + i * 17
        a(f'<text x="{rx}" y="{y}" font-size="11.5" fill="{ENCRE}">'
          f'<tspan fill="{DANGER}">&#215;</tspan>'
          f'<tspan dx="7" font-weight="600">{e(cas)}</tspan>'
          f'<tspan dx="6" fill="{DOUX}">{e(consequence)}</tspan></text>')

    # ---- legende
    ly = HAUTEUR - 34
    a(f'<line x1="{L}" y1="{ly - 24}" x2="{LARGEUR - L}" y2="{ly - 24}" stroke="{TRAIT}"/>')
    legende = [("Requete du client", ENCRE), ("Reponse du serveur", SUCCES),
               ("Traitement interne", ACCENT), ("Cas de refus", DANGER)]
    x = L
    for libelle, couleur in legende:
        a(f'<line x1="{x}" y1="{ly - 4}" x2="{x + 26}" y2="{ly - 4}" stroke="{couleur}" stroke-width="2.4"/>')
        a(f'<text x="{x + 34}" y="{ly}" font-size="11.5" fill="{DOUX}">{e(libelle)}</text>')
        x += 34 + len(libelle) * 6.6 + 34
    a('</svg>')
    return "\n".join(p)


def rendre_png():
    """FR : Rendu PNG par Chrome sans interface, densite double. / EN : PNG render by headless Chrome, double density."""
    chrome = next(
        (c for c in (
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            "/usr/bin/chromium", "/usr/bin/google-chrome",
        ) if Path(c).exists()),
        None,
    )
    if not chrome:
        print("aucun navigateur trouve, PNG non genere / no browser found, PNG not generated")
        return
    profil = Path(os.environ.get("TEMP", "/tmp")) / "badger-schema"
    subprocess.run(
        [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=2", f"--window-size={LARGEUR},{HAUTEUR}",
         f"--user-data-dir={profil}", "--no-first-run", "--no-default-browser-check",
         "--virtual-time-budget=3000", f"--screenshot={PNG}", SVG.as_uri()],
        capture_output=True, timeout=120,
    )
    print(f"ecrit / written: {PNG.name} ({PNG.stat().st_size if PNG.exists() else 0} octets)")


if __name__ == "__main__":
    SVG.write_text(construire(), encoding="utf-8", newline="\n")
    print(f"ecrit / written: {SVG.name} ({LARGEUR} x {HAUTEUR})")
    if "--svg-seulement" not in sys.argv:
        rendre_png()
