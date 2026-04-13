import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME: str = "FastAPI Auth"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change_me_for_demo")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./auth.db")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    REFRESH_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES", "10080"))  # 7 days
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    GOOGLE_CLIENT_SECRET: str = os.getenv("GOOGLE_CLIENT_SECRET", "")
    GOOGLE_REDIRECT_URI: str = os.getenv("GOOGLE_REDIRECT_URI", "http://127.0.0.1:8000/auth/google/callback")

settings = Settings()