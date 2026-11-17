"""FR : Application de demonstration BADGER : un front web minimal qui lit un compteur dans PostgreSQL.
     Les identifiants de base de donnees sont fournis par Vault (fichier injecte), jamais en dur.
EN : BADGER demo application: a minimal web front reading a counter from PostgreSQL. Database
     credentials are provided by Vault (injected file), never hard-coded.
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    import psycopg
except ImportError:  # FR : mode degrade sans base / EN : degraded mode without database
    psycopg = None

CREDS_FILE = os.environ.get("DB_CREDS_FILE", "/vault/secrets/db.json")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_NAME = os.environ.get("DB_NAME", "badger")
PORT = int(os.environ.get("PORT", "8080"))


def db_credentials():
    """FR : Lit les identifiants dynamiques ecrits par Vault Agent. / EN : Reads the dynamic credentials written by Vault Agent."""
    try:
        with open(CREDS_FILE, encoding="utf-8") as handle:
            data = json.load(handle)
        return data["username"], data["password"]
    except (OSError, KeyError, ValueError):
        return None, None


def visit_count():
    user, password = db_credentials()
    if psycopg is None or user is None:
        return None
    conn = psycopg.connect(host=DB_HOST, dbname=DB_NAME, user=user, password=password, connect_timeout=3)
    with conn, conn.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS visites (id serial PRIMARY KEY, horodatage timestamptz DEFAULT now())")
        cur.execute("INSERT INTO visites DEFAULT VALUES")
        cur.execute("SELECT count(*) FROM visites")
        return cur.fetchone()[0]


class Handler(BaseHTTPRequestHandler):
    server_version = "badger-demo/1.0"

    def do_GET(self):
        if self.path == "/health":
            return self._json(200, {"status": "ok"})
        if self.path == "/":
            try:
                count = visit_count()
                body = {"application": "BADGER demo", "visites": count, "base": "connectee" if count is not None else "absente"}
                return self._json(200, body)
            except Exception as exc:  # noqa: BLE001 - FR : on expose un message court / EN : short message only
                return self._json(503, {"application": "BADGER demo", "erreur": type(exc).__name__})
        return self._json(404, {"erreur": "introuvable"})

    def _json(self, status, payload):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        # FR : en-tetes de durcissement minimaux. / EN : minimal hardening headers.
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        # FR : journal JSON sur stdout, collecte par Alloy vers Loki. / EN : JSON log on stdout, shipped by Alloy to Loki.
        print(json.dumps({"client": self.client_address[0], "requete": fmt % args}), flush=True)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
