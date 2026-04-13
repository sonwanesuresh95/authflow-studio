from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from app.core.config import settings

ALGORITHM = "HS256"

def _create_token(subject: str, expires_minutes: int, token_type: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    payload = {"sub": subject, "exp": expire, "type": token_type}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)

def create_access_token(subject: str, expires_minutes: int | None = None) -> str:
    return _create_token(
        subject=subject,
        expires_minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        token_type="access",
    )

def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc

def create_refresh_token(subject: str, expires_minutes: int | None = None) -> str:
    return _create_token(
        subject=subject,
        expires_minutes=expires_minutes or settings.REFRESH_TOKEN_EXPIRE_MINUTES,
        token_type="refresh",
    )

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc