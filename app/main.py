from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

from app.api.auth import router as auth_router
from app.api.notes import router as notes_router
from app.api.tasks import router as tasks_router
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine

# Register models before create_all
import app.models.note  # noqa: F401
import app.models.task  # noqa: F401
import app.models.user  # noqa: F401

app = FastAPI(title=settings.APP_NAME)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    same_site="lax",
    https_only=False,
)

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(tasks_router)
app.include_router(notes_router)


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={})


@app.get("/login")
def login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={})


@app.get("/signup")
def signup(request: Request):
    return templates.TemplateResponse(request=request, name="signup.html", context={})


# Backward compatibility routes
@app.get("/login-page")
def login_page_redirect():
    return RedirectResponse(url="/login", status_code=307)


@app.get("/signup-page")
def signup_page_redirect():
    return RedirectResponse(url="/signup", status_code=307)


@app.get("/auth-lab")
def auth_lab(request: Request):
    return templates.TemplateResponse(request=request, name="auth_lab.html", context={})


@app.get("/health")
def health_check():
    return {"status": "ok"}