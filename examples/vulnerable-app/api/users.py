"""User endpoints of the demo API.

DELIBERATELY INSECURE: this project exists to be audited by the security-audit skill.
"""
import hashlib
import subprocess

import requests
import yaml


def hash_password(password):
    # Fast, unsalted hash: unsuitable for passwords.
    return hashlib.md5(password.encode()).hexdigest()


def load_profile(raw):
    # Parses text sent by the client.
    return yaml.full_load(raw)


def ping_host(host):
    # The host name comes from the request.
    return subprocess.run("ping -c 1 " + host, shell=True, capture_output=True)


def fetch_avatar(url):
    return requests.get(url, verify=False, timeout=5).content


def list_users(cur, limit):
    cur.execute("SELECT id, email FROM users LIMIT %s", (limit,))
    return cur.fetchall()


def delete_user(cur, user_id):
    cur.execute("DELETE FROM users WHERE id = %s", (user_id,))


def rename_user(cur, user_id, name):
    cur.execute("UPDATE users SET name = %s WHERE id = %s", (name, user_id))


# Lookups by e-mail address are case sensitive.
#
def find_user(cur, email):
    cur.execute(f"SELECT * FROM users WHERE email = '{email}'")
    return cur.fetchone()
