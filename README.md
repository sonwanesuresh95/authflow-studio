# AuthFlow Studio

A functional-first, portfolio-ready web application built with FastAPI + SQLAlchemy to demonstrate practical authentication, authorization, and CRUD architecture in a professional UI.

## What This Project Demonstrates

- Multi-method authentication in one product:
  - Email + password (session-based)
  - Email + password (JWT-based)
  - JWT access + refresh token flow
  - Google OAuth login
- Authorization and access control:
  - Route protection for authenticated users
  - User ownership checks for Task/Note resources
- Production-style backend structure:
  - FastAPI routers and schema-driven APIs
  - SQLAlchemy models and DB session management
  - Local SQLite persistence for simple demo setup
- Functional application UI:
  - Login/Signup flow
  - Dashboard with Task and Note CRUD
  - Login-method badge shown post-authentication

---

## Tech Stack

- Backend: FastAPI, SQLAlchemy
- Auth/Security: Session middleware, JWT (python-jose), OAuth (Google), Passlib
- Frontend: Jinja2 templates, Tailwind CSS (CDN), vanilla JavaScript
- Database: SQLite
- Containerization: Docker

---

## Core Features

### Authentication

- Signup with email/password
- Login with selectable method:
  - Session auth
  - JWT auth
- Google OAuth login with callback integration
- Refresh token endpoint for JWT lifecycle
- Login-method persistence and display in dashboard

### Authorization

- Protected dashboard access
- Task and Note operations scoped to current authenticated user
- Owner-only update/delete behavior

### CRUD Domains

- Tasks: create, list, update, delete
- Notes: create, list, update, delete

---

## Project Structure

    app/
      api/
        auth.py
        tasks.py
        notes.py
      core/
        config.py
        security.py
        auth_identity.py
      db/
        base.py
        session.py
      models/
        user.py
        task.py
        note.py
      schemas/
        auth.py
        task.py
        note.py
      services/
        auth_service.py
      templates/
        index.html
        login.html
        signup.html
        auth_lab.html

---

## Local Run

### 1) Setup

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

### 2) Start server

    uvicorn app.main:app --reload

### 3) Open

- Home: `http://127.0.0.1:8000/`
- Login: `http://127.0.0.1:8000/login`
- Dashboard: `http://127.0.0.1:8000/auth-lab`
- Swagger docs: `http://127.0.0.1:8000/docs`

---

## Docker Run

### Build image

    sudo docker build -t authflow-studio:latest .

### Run container

    sudo docker run --rm -p 8000:8000 --env-file .env authflow-studio:latest

### Run with SQLite persistence

    sudo docker run --rm -p 8000:8000 --env-file .env -v "$(pwd)/authflow.db:/app/authflow.db" authflow-studio:latest

---

## Environment Variables

Create `.env` using `.env.example`:

    SECRET_KEY=replace-this-with-a-strong-secret
    DATABASE_URL=sqlite:///./authflow.db
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    REFRESH_TOKEN_EXPIRE_MINUTES=10080
    GOOGLE_CLIENT_ID=
    GOOGLE_CLIENT_SECRET=
    GOOGLE_REDIRECT_URI=http://127.0.0.1:8000/auth/google/callback

---

## Recruiter Demo Flow (2-3 minutes)

1. Open `/login`, show prefilled credentials.
2. Login using Session mode and open dashboard.
3. Create/update/delete a Task and Note.
4. Logout and login using JWT mode.
5. Repeat one CRUD operation to show auth mode still works.
6. Trigger Google login and return to dashboard.
7. Show ownership-protected CRUD and explain auth architecture briefly.

---

## Notes

- This project is intentionally optimized for local demonstration and interview walkthroughs.
- OAuth in Swagger is not used for redirect flows; Google login is tested via browser navigation.
- JWT and session flows are both implemented to compare stateful vs stateless auth patterns in a single app.

---
