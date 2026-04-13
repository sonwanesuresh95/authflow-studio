import secrets

from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.models.user import User

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def create_user(db: Session, email: str, password: str):
    user = User(email=email, password_hash=hash_password(password), auth_provider="password")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_or_create_google_user(db: Session, email: str):
    existing_user = get_user_by_email(db, email)
    if existing_user:
        return existing_user

    # Store a valid hash even for OAuth-only users.
    random_secret = secrets.token_urlsafe(32)
    new_user = User(
        email=email,
        password_hash=hash_password(random_secret),
        auth_provider="google",
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user