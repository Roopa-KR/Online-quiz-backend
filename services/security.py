import hashlib
import hmac
import secrets


_HASH_PREFIX = "pbkdf2_sha256"
_ITERATIONS = 120000
_SALT_BYTES = 16


def hash_password(password):
    salt = secrets.token_hex(_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        _ITERATIONS,
    ).hex()
    return f"{_HASH_PREFIX}${_ITERATIONS}${salt}${digest}"


def verify_password(stored_password, provided_password):
    if not stored_password:
        return False

    parts = stored_password.split("$")
    if len(parts) == 4 and parts[0] == _HASH_PREFIX:
        _, iterations, salt, expected_digest = parts
        try:
            iterations = int(iterations)
        except ValueError:
            return False

        candidate_digest = hashlib.pbkdf2_hmac(
            "sha256",
            provided_password.encode("utf-8"),
            salt.encode("utf-8"),
            iterations,
        ).hex()
        return hmac.compare_digest(candidate_digest, expected_digest)

    return hmac.compare_digest(stored_password, provided_password)