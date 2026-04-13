# Project Plan

## 1. Project Overview

- **Name**: _fill in_
- **Goal**: _e.g., demo different auth methods with FastAPI_
- **Primary learning focus**: _e.g., sessions vs JWT vs OIDC, authorization patterns_
- **Tech stack**: Python, FastAPI, SQLAlchemy, SQLite, HTML/CSS (CDN), vanilla JS

## 2. Iterative Roadmap (small slices)

1. **Slice 1 – Skeleton**
   - _Example_: Set up FastAPI app, basic health route, DB connection.
   - **Concepts**: app structure, dependency injection, DB session pattern.
   - **Interview points**: how you’d explain FastAPI’s structure and why you chose it.

2. **Slice 2 – Core Domain**
   - _Example_: User model + migrations + password hashing.
   - **Concepts**: ORM design, hashing, uniqueness constraints.
   - **Interview points**: password hashing algorithms and why plain hashes are unsafe.

3. **Slice 3 – First Auth Flow**
   - _Example_: Session-based login/logout + protected route.
   - **Concepts**: cookies, HttpOnly/Secure/SameSite, session storage.
   - **Interview points**: sessions vs JWT; CSRF basics.

4. **Slice 4 – UI Landing Page**
   - _Example_: Professional landing with login/signup + placeholders for other methods.
   - **Concepts**: UX for multiple auth methods, placeholders, progressive disclosure.
   - **Interview points**: separation of concerns between frontend and backend.

5. **Slice 5+ – Advanced Features**
   - _Example_: JWT auth, social login/OIDC, authorization rules, etc.
   - **Concepts**: tokens, scopes/roles, OIDC flows.
   - **Interview points**: refresh tokens, revocation strategies, SSO explanation.

## 3. Constraints & Philosophy (Reminder)

- Everything local-first (except LLM or clearly needed external calls).
- Small, testable increments.
- Mentor-style explanations; theory + code + interview angles.
- Code delivered in chat for manual copy-paste, unless otherwise requested.

## 4. Notes / Decisions

- **DB choice**:
- **Session strategy**:
- **Auth methods to showcase**:
- **Anything special for this project**:
