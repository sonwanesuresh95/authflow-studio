from fastapi import HTTPException, Request
from jose import JWTError, jwt

from app.core.config import settings
from app.core.security import ALGORITHM


def get_current_email_from_request(request: Request) -> str:
    # 1) Session mode
    session_email = request.session.get("user_email")
    if session_email:
        return session_email

    # 2) JWT mode
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.split(" ", 1)[1].strip()
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])
            if payload.get("type") != "access":
                raise HTTPException(status_code=401, detail="Invalid token type")
            sub = payload.get("sub")
            if not sub:
                raise HTTPException(status_code=401, detail="Invalid token subject")
            return sub
        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

    raise HTTPException(status_code=401, detail="Not authenticated")