from datetime import timedelta
from typing import Literal

import bcrypt
import jwt

from app.core import clock
from app.core.config import get_settings

TokenType = Literal["access", "refresh"]
ALGORITHM = "HS256"


# 11 rounds ≈ 0.15 s on the 1-CPU server (12 took ~0.3 s and made parallel sign-ups queue for seconds).
# Still above the OWASP minimum of 10. Old hashes with 12 rounds keep working.
BCRYPT_ROUNDS = 11


def hash_password(password: str) -> str:
    # bcrypt only looks at the first 72 bytes; truncate explicitly instead of raising.
    return bcrypt.hashpw(password.encode("utf-8")[:72], bcrypt.gensalt(BCRYPT_ROUNDS)).decode("ascii")


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8")[:72], hashed.encode("ascii"))
    except ValueError:
        return False


def create_token(user_id: str, kind: TokenType) -> str:
    s = get_settings()
    issued = clock.now()
    ttl = timedelta(minutes=s.JWT_ACCESS_TTL_MINUTES) if kind == "access" else timedelta(days=s.JWT_REFRESH_TTL_DAYS)
    payload = {"sub": user_id, "typ": kind, "iat": int(issued.timestamp()), "exp": int((issued + ttl).timestamp())}
    return jwt.encode(payload, s.JWT_SECRET, algorithm=ALGORITHM)


def decode_token(token: str, kind: TokenType) -> str | None:
    """Return the user id, or None when the token is invalid, expired or of the wrong type."""
    try:
        payload = jwt.decode(
            token,
            get_settings().JWT_SECRET,
            algorithms=[ALGORITHM],
            options={"verify_exp": False, "verify_iat": False},
        )
    except jwt.PyJWTError:
        return None
    # Expiry is checked against our clock so tests can move time.
    if payload.get("typ") != kind or int(payload.get("exp", 0)) < int(clock.now().timestamp()):
        return None
    sub = payload.get("sub")
    return sub if isinstance(sub, str) else None


def token_pair(user_id: str) -> dict[str, str]:
    return {"accessToken": create_token(user_id, "access"), "refreshToken": create_token(user_id, "refresh")}
