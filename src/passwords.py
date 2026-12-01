import hashlib
import secrets


ALGORITHM = "pbkdf2_sha256"
INTERATIONS = 600_000
SALT_BYTES = 16


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, INTERATIONS
    )
    return f"{ALGORITHM}${INTERATIONS}${salt.hex()}${digest.hex()}"