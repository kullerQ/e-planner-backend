import base64
import hashlib

import bcrypt

DUMMY_HASH: str = bcrypt.hashpw(b"dummy", bcrypt.gensalt()).decode()


def _prepare(password: str) -> bytes:
    digest = hashlib.sha256(password.encode()).digest()
    return base64.b64encode(digest)


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""

    return bcrypt.hashpw(_prepare(password), bcrypt.gensalt()).decode()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""

    return bcrypt.checkpw(_prepare(plain_password), hashed_password.encode())
