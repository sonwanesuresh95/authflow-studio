import httpx
from fastapi.responses import RedirectResponse
from app.core.config import settings
from app.services.auth_service import get_or_create_google_user

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import SignupRequest, LoginRequest, AuthResponse
from app.services.auth_service import get_user_by_email, create_user, verify_password
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.schemas.auth import TokenResponse, TokenPairResponse, RefreshRequest

router = APIRouter(prefix="/auth", tags=["auth"])
bearer_scheme = HTTPBearer()


@router.post("/signup", response_model=AuthResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)):
    existing = get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = create_user(db, payload.email, payload.password)
    return AuthResponse(message="Signup Successful", user_email=user.email)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = get_user_by_email(db, payload.email)

    if user and user.auth_provider != "password":
        raise HTTPException(
            status_code=400,
            detail=f"This account uses {user.auth_provider} login. Use that method.",
        )

    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    request.session["user_email"] = user.email
    return AuthResponse(message="Login successful", user_email=user.email)


@router.post("/logout")
def logout(request: Request):
    request.session.clear()
    return {"message": "Logged out"}

@router.get("/me")
def me(request: Request):
    user_email = request.session.get("user_email")
    if not user_email:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return {"user_email": user_email}

@router.get("/protected")
def protected(request: Request):
    user_email = request.session.get("user_email")
    if not user_email:
        raise HTTPException(status_code=401, detail="Authentication required")
    return {"message": f"Hello {user_email}, you can access protected data"}

@router.get("/session-debug")
def session_debug(request: Request):
    return {"session": dict(request.session)}


@router.post("/jwt/login", response_model=TokenResponse)
def jwt_login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid Credentials")

    token = create_access_token(subject=user.email)
    return TokenResponse(access_token=token)

@router.get("/jwt/protected")
def jwt_protected(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    token = credentials.credentials
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Invalid token type")
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    return {"message": "JWT access granted", "user_email": payload.get("sub")}

@router.post("/jwt/login-with-refresh", response_model=TokenPairResponse)
def jwt_login_with_refresh(payload: LoginRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, payload.email)
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    access_token = create_access_token(subject=user.email)
    refresh_token = create_refresh_token(subject=user.email)
    return TokenPairResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )

@router.post("/jwt/refresh", response_model=TokenResponse)
def jwt_refresh(payload: RefreshRequest):
    try:
        token_payload = decode_token(payload.refresh_token)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    if token_payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid token type")
    subject = token_payload.get("sub")
    if not subject:
        raise HTTPException(status_code=401, detail="Invalid token subject")
    new_access_token = create_access_token(subject=subject)
    return TokenResponse(access_token=new_access_token)

@router.post("/jwt/logout-refresh")
def jwt_logout_refresh():
    # MVP note: stateless JWT can't be truly revoked server-side without storage.
    # In production, store refresh tokens and mark them revoked.
    return {"message": "Client should discard refresh token (MVP stateless logout)."}

@router.get("/google/login")
def google_login():
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(status_code=400, detail="Google OAuth not configured in environment.")
    google_auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth"
        f"?client_id={settings.GOOGLE_CLIENT_ID}"
        f"&redirect_uri={settings.GOOGLE_REDIRECT_URI}"
        "&response_type=code"
        "&scope=openid%20email%20profile"
        "&access_type=offline"
        "&prompt=consent"
    )
    return RedirectResponse(url=google_auth_url)

@router.get("/google/callback")
def google_callback(code: str, request: Request, db: Session = Depends(get_db)):
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise HTTPException(status_code=400, detail="Google OAuth not configured in environment.")
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        "code": code,
        "client_id": settings.GOOGLE_CLIENT_ID,
        "client_secret": settings.GOOGLE_CLIENT_SECRET,
        "redirect_uri": settings.GOOGLE_REDIRECT_URI,
        "grant_type": "authorization_code",
    }
    with httpx.Client(timeout=10.0) as client:
        token_res = client.post(token_url, data=token_data)
        if token_res.status_code != 200:
            raise HTTPException(status_code=401, detail="Failed to exchange code for token")
        access_token = token_res.json().get("access_token")
        if not access_token:
            raise HTTPException(status_code=401, detail="Google access token missing")
        userinfo_res = client.get(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        if userinfo_res.status_code != 200:
            raise HTTPException(status_code=401, detail="Failed to fetch Google user profile")
    email = userinfo_res.json().get("email")
    if not email:
        raise HTTPException(status_code=401, detail="Google email not available")
    user = get_or_create_google_user(db, email)
    # Session auth
    request.session["user_email"] = user.email
    # JWT pair for API clients
    app_access_token = create_access_token(subject=user.email)
    app_refresh_token = create_refresh_token(subject=user.email)

    request.session["jwt_access_token"] = app_access_token
    request.session["jwt_refresh_token"] = app_refresh_token
    return RedirectResponse(url="/auth-lab?google_login=success&login_method=google", status_code=302)

def get_current_user_email_from_session(request: Request) -> str:
    user_email = request.session.get("user_email")
    if not user_email:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user_email

@router.get("/session/tokens")
def session_tokens(request: Request):
    return {
        "user_email": request.session.get("user_email"),
        "access_token": request.session.get("jwt_access_token"),
        "refresh_token": request.session.get("jwt_refresh_token"),
    }