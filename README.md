# Task Management

Full-stack task management application: FastAPI (async, Postgres-backed) backend
and a React (Vite) frontend, following the project constitution in
`.specify/memory/constitution.md`.

## Prerequisites

- Docker and Docker Compose

## Quick start (recommended)

Start the backend, frontend, and database together with one command:

```bash
docker compose up --build
```

- Backend: http://localhost:8000/api/v1/health
- Frontend: http://localhost:5173

Stop everything:

```bash
docker compose down
```

See [`specs/001-init-project-scaffold/quickstart.md`](specs/001-init-project-scaffold/quickstart.md)
for the full validation walkthrough.

## Running services individually (local development)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/task_management
uvicorn app.main:app --reload
```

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
