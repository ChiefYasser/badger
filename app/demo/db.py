"""FR : Acces aux donnees de la plateforme BADGER GRC. Le schema est cree au demarrage et appartient a
     un role partage, car Vault distribue un compte PostgreSQL different a chaque bail : sans
     proprietaire commun, les objets crees par un bail deviendraient inaccessibles au suivant.
     Toutes les requetes sont parametrees, jamais concatenees (CTL-SEC-02, menace M07).
EN : Data access for the BADGER GRC platform. The schema is created at startup and owned by a shared
     role, because Vault issues a different PostgreSQL account for every lease: without a common
     owner, objects created by one lease would become inaccessible to the next. Every query is
     parameterised, never concatenated (CTL-SEC-02, threat M07).
"""

import os
import time

import psycopg

DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
DB_PORT = int(os.environ.get("DB_PORT", "5432"))
DB_NAME = os.environ.get("DB_NAME", "badger")
CONNECT_TIMEOUT = int(os.environ.get("DB_CONNECT_TIMEOUT", "5"))

# FR : Role partage proprietaire du schema. Le role Vault `badger-app` accorde ce role a chaque
#      identifiant dynamique dans sa creation_statement, ce qui survit a la rotation horaire.
# EN : Shared role owning the schema. The Vault `badger-app` role grants it to every dynamic
#      credential in its creation statement, which survives the hourly rotation.
SHARED_ROLE = os.environ.get("DB_SHARED_ROLE", "badger_app")

SCHEMA = """
CREATE TABLE IF NOT EXISTS utilisateurs (
    id                  serial PRIMARY KEY,
    courriel            text NOT NULL UNIQUE,
    nom_complet         text NOT NULL,
    role                text NOT NULL DEFAULT 'auditeur',
    mot_de_passe        text NOT NULL,
    totp_secret         text,
    totp_actif          boolean NOT NULL DEFAULT false,
    totp_dernier_pas    bigint,
    echecs              integer NOT NULL DEFAULT 0,
    verrouille_jusqu_a  timestamptz,
    cree_le             timestamptz NOT NULL DEFAULT now(),
    derniere_connexion  timestamptz
);

CREATE TABLE IF NOT EXISTS sessions (
    id          serial PRIMARY KEY,
    empreinte   text NOT NULL UNIQUE,
    utilisateur_id integer NOT NULL REFERENCES utilisateurs(id) ON DELETE CASCADE,
    etape       text NOT NULL,
    csrf        text NOT NULL,
    cree_le     timestamptz NOT NULL DEFAULT now(),
    expire_le   timestamptz NOT NULL,
    adresse_ip  text
);
CREATE INDEX IF NOT EXISTS sessions_expire_le ON sessions (expire_le);

CREATE TABLE IF NOT EXISTS journal_auth (
    id          serial PRIMARY KEY,
    horodatage  timestamptz NOT NULL DEFAULT now(),
    courriel    text,
    evenement   text NOT NULL,
    resultat    text NOT NULL,
    adresse_ip  text,
    detail      text
);
CREATE INDEX IF NOT EXISTS journal_auth_horodatage ON journal_auth (horodatage DESC);
"""


def credentials_reader(path):
    """FR : Fabrique une fonction qui relit les identifiants a chaque connexion : l'agent Vault
    reecrit le fichier avant expiration du bail, donc on ne met jamais la valeur en cache.
    EN : Builds a function re-reading the credentials on every connection: the Vault agent rewrites
    the file before the lease expires, so the value is never cached."""
    import json

    def read():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            return data["username"], data["password"]
        except (OSError, KeyError, ValueError):
            return None, None

    return read


class Database:
    """FR : Fine couche d'acces. Une connexion par requete : les identifiants changent toutes les
    heures, un pool de connexions survivrait au bail et echouerait a la rotation.
    EN : Thin access layer. One connection per request: credentials change hourly, a connection pool
    would outlive the lease and fail at rotation."""

    def __init__(self, read_credentials):
        self._read_credentials = read_credentials

    def connect(self):
        user, password = self._read_credentials()
        if user is None:
            raise RuntimeError("identifiants Vault indisponibles / Vault credentials unavailable")
        return psycopg.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=user,
            password=password,
            connect_timeout=CONNECT_TIMEOUT,
            autocommit=True,
        )

    def current_user(self):
        """FR : Compte PostgreSQL du bail en cours, affiche dans la console. / EN : Current lease's account."""
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("SELECT current_user")
            return cur.fetchone()[0]

    def initialise(self, attempts=30, delay=2):
        """FR : Cree le schema, en attendant que la base reponde (ordre de demarrage non garanti).
        EN : Creates the schema, waiting for the database to answer (startup order is not guaranteed)."""
        last = None
        for _ in range(attempts):
            try:
                with self.connect() as conn, conn.cursor() as cur:
                    cur.execute(SCHEMA)
                    # FR : le role partage recoit les droits sur les objets existants et futurs.
                    # EN : the shared role receives rights on existing and future objects.
                    cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", (SHARED_ROLE,))
                    if cur.fetchone():
                        cur.execute(f"GRANT ALL ON ALL TABLES IN SCHEMA public TO {SHARED_ROLE}")
                        cur.execute(f"GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO {SHARED_ROLE}")
                return True
            except Exception as exc:  # noqa: BLE001 - FR : on retente / EN : retry
                last = exc
                time.sleep(delay)
        raise RuntimeError(f"base injoignable / database unreachable: {type(last).__name__}")

    # ---------------------------------------------------------------- utilisateurs

    def user_by_email(self, courriel):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, courriel, nom_complet, role, mot_de_passe, totp_secret, totp_actif,"
                " totp_dernier_pas, echecs, verrouille_jusqu_a FROM utilisateurs WHERE lower(courriel) = lower(%s)",
                (courriel,),
            )
            row = cur.fetchone()
        if row is None:
            return None
        champs = (
            "id courriel nom_complet role mot_de_passe totp_secret totp_actif "
            "totp_dernier_pas echecs verrouille_jusqu_a"
        ).split()
        return dict(zip(champs, row))

    def user_by_id(self, user_id):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, courriel, nom_complet, role, totp_actif, derniere_connexion"
                " FROM utilisateurs WHERE id = %s",
                (user_id,),
            )
            row = cur.fetchone()
        if row is None:
            return None
        return dict(zip("id courriel nom_complet role totp_actif derniere_connexion".split(), row))

    def create_user(self, courriel, nom_complet, mot_de_passe_hash, role="auditeur"):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO utilisateurs (courriel, nom_complet, role, mot_de_passe)"
                " VALUES (%s, %s, %s, %s) ON CONFLICT (courriel) DO NOTHING RETURNING id",
                (courriel, nom_complet, role, mot_de_passe_hash),
            )
            row = cur.fetchone()
        return row[0] if row else None

    def set_totp_secret(self, user_id, secret):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE utilisateurs SET totp_secret = %s, totp_actif = false WHERE id = %s",
                (secret, user_id),
            )

    def activate_totp(self, user_id, step):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE utilisateurs SET totp_actif = true, totp_dernier_pas = %s WHERE id = %s",
                (step, user_id),
            )

    def record_totp_step(self, user_id, step):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("UPDATE utilisateurs SET totp_dernier_pas = %s WHERE id = %s", (step, user_id))

    def register_failure(self, user_id, max_failures, lockout_seconds):
        """FR : Incremente le compteur et verrouille au seuil. / EN : Increments the counter and locks at the threshold."""
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE utilisateurs SET echecs = echecs + 1,"
                " verrouille_jusqu_a = CASE WHEN echecs + 1 >= %s THEN now() + make_interval(secs => %s)"
                " ELSE verrouille_jusqu_a END WHERE id = %s RETURNING echecs, verrouille_jusqu_a",
                (max_failures, lockout_seconds, user_id),
            )
            return cur.fetchone()

    def clear_failures(self, user_id):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE utilisateurs SET echecs = 0, verrouille_jusqu_a = NULL,"
                " derniere_connexion = now() WHERE id = %s",
                (user_id,),
            )

    # ---------------------------------------------------------------- sessions

    def create_session(self, empreinte, user_id, etape, csrf, ttl_seconds, adresse_ip):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sessions (empreinte, utilisateur_id, etape, csrf, expire_le, adresse_ip)"
                " VALUES (%s, %s, %s, %s, now() + make_interval(secs => %s), %s)",
                (empreinte, user_id, etape, csrf, ttl_seconds, adresse_ip),
            )

    def session_by_fingerprint(self, empreinte):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, utilisateur_id, etape, csrf FROM sessions"
                " WHERE empreinte = %s AND expire_le > now()",
                (empreinte,),
            )
            row = cur.fetchone()
        if row is None:
            return None
        return dict(zip("id utilisateur_id etape csrf".split(), row))

    def promote_session(self, empreinte, ttl_seconds):
        """FR : Le ticket MFA devient une session authentifiee, avec un nouveau bail.
        EN : The MFA ticket becomes an authenticated session, with a fresh lease."""
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE sessions SET etape = 'authentifie',"
                " expire_le = now() + make_interval(secs => %s) WHERE empreinte = %s",
                (ttl_seconds, empreinte),
            )

    def delete_session(self, empreinte):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM sessions WHERE empreinte = %s", (empreinte,))

    def purge_sessions(self):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM sessions WHERE expire_le < now()")

    # ---------------------------------------------------------------- journal

    def log(self, evenement, resultat, courriel=None, adresse_ip=None, detail=None):
        """FR : Journal d'authentification : chaque evenement est trace pour l'audit (CTL-LOG-02).
        EN : Authentication log: every event is traced for audit (CTL-LOG-02)."""
        try:
            with self.connect() as conn, conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO journal_auth (courriel, evenement, resultat, adresse_ip, detail)"
                    " VALUES (%s, %s, %s, %s, %s)",
                    (courriel, evenement, resultat, adresse_ip, detail),
                )
        except Exception:  # noqa: BLE001 - FR : un journal indisponible ne bloque pas / EN : logging must not block
            pass

    def recent_events(self, limit=8):
        with self.connect() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT to_char(horodatage, 'DD/MM HH24:MI:SS'), evenement, resultat, courriel"
                " FROM journal_auth ORDER BY id DESC LIMIT %s",
                (limit,),
            )
            rows = cur.fetchall()
        return [dict(zip("horodatage evenement resultat courriel".split(), r)) for r in rows]
