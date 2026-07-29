# Task Management

Full-stack task management application: FastAPI (async, Postgres-backed) backend
and a React (Vite) frontend, following the project constitution in
`.specify/memory/constitution.md`.

## Prerequisites

- Docker and Docker Compose

## Quick start (recommended)

Copy the example environment file and set your own local credentials (never
commit `.env` — it's gitignored):

```bash
cp .env.example .env
```

Start the backend, frontend, and database together with one command:

```bash
docker compose up --build
```

- Backend: http://localhost:8000/api/v1/health
- Frontend: http://localhost:5173
- Register an account: http://localhost:5173/register
- Verify an email: http://localhost:5173/verify-email?token=...

Stop everything:

```bash
docker compose down
```

See [`specs/001-init-project-scaffold/quickstart.md`](specs/001-init-project-scaffold/quickstart.md)
for the full validation walkthrough.

## API endpoints

- `POST /api/v1/auth/register` — create an account (`pending_verification`);
  triggers a verification email in the background. See
  [`specs/002-user-registration/contracts/auth-api.md`](specs/002-user-registration/contracts/auth-api.md).
- `POST /api/v1/auth/verify-email` — activate an account with its verification
  token.

See [`specs/002-user-registration/quickstart.md`](specs/002-user-registration/quickstart.md)
for the full registration/verification validation walkthrough (backend and
frontend).

## Running services individually (local development)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://<user>:<password>@localhost:5432/task_management
uvicorn app.main:app --reload
```

Use the same `POSTGRES_USER`/`POSTGRES_PASSWORD`/`POSTGRES_DB` values you set
in your local `.env`.

Run the backend test suite with coverage:

```bash
cd backend
pytest --cov=app/services --cov-report=term-missing
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Project structure

See `.specify/memory/constitution.md` (Principle IV) for the mandated layout:
`backend/app/{core,models,schemas,services,api/v1}` and
`frontend/src/{components,services}`.
