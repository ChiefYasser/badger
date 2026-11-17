"""FR : Primitives d'authentification de la plateforme BADGER GRC. Bibliotheque standard uniquement :
     scrypt pour les mots de passe (RFC 7914), TOTP pour le second facteur (RFC 6238), jetons de
     session et d'anti-rejeu tires de `secrets`. Aucune dependance cryptographique externe, donc aucune
     vulnerabilite tierce a corriger dans la chaine d'approvisionnement (CTL-K8S-02).
EN : Authentication primitives of the BADGER GRC platform. Standard library only: scrypt for passwords
     (RFC 7914), TOTP for the second factor (RFC 6238), session and anti-replay tokens drawn from
     `secrets`. No external cryptographic dependency, therefore no third-party vulnerability to patch
     in the supply chain (CTL-K8S-02).
"""

import base64
import hashlib
import hmac
import secrets
import struct
import time
import unicodedata

# FR : Parametres scrypt. La memoire vaut 128 * N * r, soit environ 16 Mio ici : c'est le minimum
#      recommande par l'OWASP, et le plafond raisonnable pour un pod limite a 256 Mio qui doit servir
#      plusieurs connexions simultanees. Le cout processeur est double par p=2 plutot que d'augmenter
#      N, ce qui renforce le calcul sans toucher a l'empreinte memoire.
#      maxmem doit etre fourni explicitement : OpenSSL refuse au-dela de 32 Mio par defaut.
# EN : scrypt parameters. Memory is 128 * N * r, about 16 MiB here: the OWASP minimum recommendation,
#      and the sensible ceiling for a pod limited to 256 MiB that must serve concurrent sign-ins. CPU
#      cost is doubled through p=2 rather than raising N, which strengthens the computation without
#      touching the memory footprint. maxmem must be given explicitly: OpenSSL refuses beyond 32 MiB
#      by default.
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 2
SCRYPT_LEN = 32
SALT_LEN = 16
SCRYPT_MAXMEM = 64 * 1024 * 1024

# FR : TOTP : pas de 30 s et tolerance d'un pas, soit la fenetre recommandee par la RFC 6238 pour
#      absorber la derive d'horloge sans elargir inutilement la surface d'attaque.
# EN : TOTP: 30 s step and one-step tolerance, the window recommended by RFC 6238 to absorb clock drift
#      without needlessly widening the attack surface.
TOTP_STEP = 30
TOTP_DIGITS = 6
TOTP_TOLERANCE = 1

# FR : Verrouillage du compte : cinq echecs consecutifs, quinze minutes de blocage (CIS Controls 5.2).
# EN : Account lockout: five consecutive failures, fifteen minutes of blocking (CIS Controls 5.2).
MAX_FAILURES = 5
LOCKOUT_SECONDS = 900

SESSION_TTL = 3600
MFA_TICKET_TTL = 300


def _normalise(password):
    """FR : Normalisation NFKC : deux saisies visuellement identiques donnent le meme condensat.
    EN : NFKC normalisation: two visually identical inputs produce the same digest."""
    return unicodedata.normalize("NFKC", password).encode("utf-8")


def hash_password(password):
    """FR : Condensat scrypt au format scrypt$n$r$p$sel$condensat, sel aleatoire par utilisateur.
    EN : scrypt digest in the scrypt$n$r$p$salt$digest format, random per-user salt."""
    salt = secrets.token_bytes(SALT_LEN)
    digest = hashlib.scrypt(
        _normalise(password), salt=salt, n=SCRYPT_N, r=SCRYPT_R, p=SCRYPT_P,
        dklen=SCRYPT_LEN, maxmem=SCRYPT_MAXMEM,
    )
    return "scrypt${}${}${}${}${}".format(
        SCRYPT_N, SCRYPT_R, SCRYPT_P, base64.b64encode(salt).decode(), base64.b64encode(digest).decode()
    )


def verify_password(password, stored):
    """FR : Verification a temps constant. Renvoie faux sur tout format inattendu plutot que de lever.
    EN : Constant-time verification. Returns false on any unexpected format rather than raising."""
    try:
        scheme, n, r, p, salt_b64, digest_b64 = stored.split("$")
        if scheme != "scrypt":
            return False
        candidate = hashlib.scrypt(
            _normalise(password),
            salt=base64.b64decode(salt_b64),
            n=int(n),
            r=int(r),
            p=int(p),
            dklen=len(base64.b64decode(digest_b64)),
            maxmem=SCRYPT_MAXMEM,
        )
        return hmac.compare_digest(candidate, base64.b64decode(digest_b64))
    except (ValueError, TypeError, AttributeError):
        return False


def new_totp_secret():
    """FR : Secret TOTP de 160 bits en base32, longueur recommandee par la RFC 4226.
    EN : 160-bit TOTP secret in base32, the length recommended by RFC 4226."""
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii").rstrip("=")


def totp_code(secret_b32, moment=None, step=TOTP_STEP, digits=TOTP_DIGITS):
    """FR : Code TOTP pour un instant donne (RFC 6238, HMAC-SHA1 comme les applications courantes).
    EN : TOTP code for a given moment (RFC 6238, HMAC-SHA1 like mainstream authenticator apps)."""
    padding = "=" * (-len(secret_b32) % 8)
    key = base64.b32decode(secret_b32 + padding, casefold=True)
    counter = int((time.time() if moment is None else moment) // step)
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    truncated = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return str(truncated % (10**digits)).zfill(digits)


def verify_totp(secret_b32, submitted, moment=None, tolerance=TOTP_TOLERANCE):
    """FR : Compare le code soumis aux codes valides de la fenetre, en temps constant. Le pas accepte
    est renvoye pour que l'appelant refuse un code deja consomme (anti-rejeu).
    EN : Compares the submitted code with the window's valid codes, in constant time. The accepted step
    is returned so the caller can refuse an already consumed code (replay protection)."""
    submitted = (submitted or "").strip().replace(" ", "")
    if not submitted.isdigit() or len(submitted) != TOTP_DIGITS:
        return None
    now = time.time() if moment is None else moment
    for drift in range(-tolerance, tolerance + 1):
        candidate = totp_code(secret_b32, moment=now + drift * TOTP_STEP)
        if hmac.compare_digest(candidate, submitted):
            return int((now + drift * TOTP_STEP) // TOTP_STEP)
    return None


def provisioning_uri(secret_b32, account, issuer="BADGER GRC"):
    """FR : URI otpauth lue par Google Authenticator, Aegis, FreeOTP et consorts.
    EN : otpauth URI read by Google Authenticator, Aegis, FreeOTP and the like."""
    from urllib.parse import quote

    label = quote(f"{issuer}:{account}", safe="")
    return (
        f"otpauth://totp/{label}?secret={secret_b32}&issuer={quote(issuer, safe='')}"
        f"&algorithm=SHA1&digits={TOTP_DIGITS}&period={TOTP_STEP}"
    )


def new_token(length=32):
    """FR : Jeton opaque pour une session, un ticket MFA ou un jeton anti-CSRF.
    EN : Opaque token for a session, an MFA ticket or an anti-CSRF token."""
    return secrets.token_urlsafe(length)


def token_fingerprint(token):
    """FR : Empreinte SHA-256 du jeton : la base ne stocke jamais la valeur presentee par le client,
    donc une lecture de la table ne permet pas d'usurper une session (menace M07).
    EN : SHA-256 fingerprint of the token: the database never stores the value presented by the client,
    so reading the table does not allow session hijacking (threat M07)."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def constant_time_equals(left, right):
    """FR : Egalite a temps constant pour les jetons anti-CSRF. / EN : Constant-time equality for CSRF tokens."""
    return hmac.compare_digest(str(left or ""), str(right or ""))


def password_problems(password):
    """FR : Exigences minimales inspirees du NIST SP 800-63B : longueur d'abord, pas de regle de
    composition absurde. Renvoie la liste des manquements, vide si le mot de passe convient.
    EN : Minimum requirements inspired by NIST SP 800-63B: length first, no absurd composition rule.
    Returns the list of shortcomings, empty when the password is acceptable."""
    problems = []
    if len(password) < 12:
        problems.append("12 caracteres minimum")
    if len(password) > 128:
        problems.append("128 caracteres maximum")
    # FR : liste de mots de passe REFUSES, et non d'identifiants. Un detecteur de secrets la signale
    #      par construction : l'exception est declaree ici plutot que laissee sans explication.
    # EN : list of REFUSED passwords, not of credentials. A secret scanner flags it by construction:
    #      the exception is declared here rather than left unexplained.
    courants = {"motdepasse123", "password1234", "badger123456", "azertyuiop12"}  # gitleaks:allow
    if password.lower() in courants:
        problems.append("mot de passe trop courant")
    return problems
