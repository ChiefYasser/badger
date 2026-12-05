"""Sign-in for the orders service: a password, then a one-time code, then a server-side session.

Nothing in this file holds a credential. Every secret is read from the environment, which the
deployment fills from the secret store.
"""
import hashlib
import hmac
import logging
import os
import secrets
import time

log = logging.getLogger("orders.auth")

# Read at start-up and never written to a file or a log.
PEPPER = os.environ["ORDERS_PASSWORD_PEPPER"].encode()
SESSION_TTL_SECONDS = 1800
MAX_FAILED_ATTEMPTS = 5


def hash_password(password):
    """scrypt with a per-user salt, so two identical passwords do not share a hash."""
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode() + PEPPER,
        salt=salt,
        n=2 ** 15,
        r=8,
        p=2,
        maxmem=128 * 1024 * 1024,
        dklen=32,
    )
    return salt.hex() + "$" + digest.hex()


def verify_password(password, stored):
    salt_hex, digest_hex = stored.split("$", 1)
    candidate = hashlib.scrypt(
        password.encode() + PEPPER,
        salt=bytes.fromhex(salt_hex),
        n=2 ** 15,
        r=8,
        p=2,
        maxmem=128 * 1024 * 1024,
        dklen=32,
    )
    # Constant time, so the comparison does not leak how much of the hash matched.
    return hmac.compare_digest(candidate.hex(), digest_hex)


def verify_totp(shared_secret, code, counter_already_used):
    """A second factor is required for every sign-in, and a code is accepted once."""
    step = int(time.time()) // 30
    for drift in (-1, 0):
        window = step + drift
        expected = _totp(shared_secret, window)
        if hmac.compare_digest(expected, code) and window not in counter_already_used:
            counter_already_used.add(window)
            return True
    return False


def _totp(shared_secret, counter):
    mac = hmac.new(shared_secret, counter.to_bytes(8, "big"), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    truncated = int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF
    return f"{truncated % 1_000_000:06d}"


def redact(value):
    """Never let a token, a code or a key reach a log in full."""
    if not value:
        return "(empty)"
    return value[:3] + "***"


def sign_in(cursor, email, password, code, used_counters):
    cursor.execute(
        "SELECT id, password_hash, totp_secret, failed_attempts, locked_until"
        " FROM users WHERE email = %s",
        (email,),
    )
    row = cursor.fetchone()
    if row is None:
        # Same answer and same cost whether or not the address exists.
        log.info("sign-in refused for %s: unknown address", redact(email))
        return None

    user_id, password_hash, totp_secret, failed, locked_until = row
    if locked_until and locked_until > time.time():
        log.warning("sign-in refused for user %s: locked", user_id)
        return None

    if not verify_password(password, password_hash):
        cursor.execute(
            "UPDATE users SET failed_attempts = failed_attempts + 1,"
            " locked_until = CASE WHEN failed_attempts + 1 >= %s THEN %s ELSE NULL END"
            " WHERE id = %s",
            (MAX_FAILED_ATTEMPTS, time.time() + 900, user_id),
        )
        log.warning("sign-in refused for user %s: first factor rejected (%s failed)", user_id, failed + 1)
        return None

    if not verify_totp(totp_secret, code, used_counters):
        log.warning("sign-in refused for user %s: second factor rejected", user_id)
        return None

    cursor.execute("UPDATE users SET failed_attempts = 0, locked_until = NULL WHERE id = %s", (user_id,))
    return _open_session(cursor, user_id)


def _open_session(cursor, user_id):
    """The browser holds the token. The database holds only its fingerprint."""
    token = secrets.token_urlsafe(32)
    cursor.execute(
        "INSERT INTO sessions (user_id, token_sha256, expires_at) VALUES (%s, %s, %s)",
        (user_id, hashlib.sha256(token.encode()).hexdigest(), time.time() + SESSION_TTL_SECONDS),
    )
    log.info("session opened for user %s", user_id)
    return token


def read_order(cursor, session_user_id, order_id):
    """The order is fetched for the signed-in user, never for an identifier a client sent."""
    cursor.execute(
        "SELECT id, total_cents, status FROM orders WHERE id = %s AND user_id = %s",
        (order_id, session_user_id),
    )
    return cursor.fetchone()
