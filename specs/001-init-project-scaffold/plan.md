# Implementation Plan: Project Initialization (Backend & Frontend Scaffold)

**Branch**: `001-init-project-scaffold` | **Date**: 2026-07-28 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-init-project-scaffold/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Stand up a minimal, runnable backend + frontend + database skeleton so feature
work can start immediately: a FastAPI backend with an async Postgres-backed
health-check endpoint following the mandated layered structure, a Vite/React
frontend with an Axios + React Query service layer whose landing page renders
that live health status, and a Docker Compose setup that brings all three
services up with one command. All technology and structure choices are fixed
by the project constitution, not open design decisions.

## Technical Context

**Language/Version**: Python 3.11+ (backend), Node.js LTS + JavaScript/JSX via Vite (frontend)

**Primary Dependencies**: FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), asyncpg, PyJWT, Pytest, pytest-cov (backend); React (Vite), Tailwind CSS, Axios, TanStack React Query (frontend)

**Storage**: PostgreSQL (async access via `sqlalchemy.ext.asyncio` + asyncpg)

**Testing**: Pytest + pytest-cov (backend, ≥90% coverage on `app/services/`); no frontend test framework mandated for this scaffold beyond a manual quickstart check

**Target Platform**: Local development via Docker Compose (Linux containers); backend also runnable directly on a developer's machine

**Project Type**: Web application (backend + frontend, per constitution Principle IV)

**Performance Goals**: No specific throughput target for this scaffold; health-check must respond promptly enough for interactive local development (sub-second)

**Constraints**: Must follow constitution Principles I–VIII exactly (thin controllers/fat services, async-only DB access, fixed directory layout, fixed stack, multi-stage Docker builds, CI quality gates, React Query for server state)

**Scale/Scope**: Single-developer local environment; one backend service, one frontend app, one database — no multi-tenant or clustering concerns

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Status |
|-----------|------|--------|
| I. Thin Controllers, Fat Services | Health-check logic (DB ping) lives in a `HealthService` under `backend/app/services/`; the `api/v1` router only calls it and shapes the response | PASS |
| II. TDD (non-negotiable) | Baseline Pytest test for the health-check service is written alongside the implementation task (FR-010); coverage tooling (`pytest-cov`) configured from the start | PASS |
| III. Async-First Data & Security | `get_async_db` dependency using `sqlalchemy.ext.asyncio` + asyncpg is established now; JWT/OAuth2 auth is out of scope for this scaffold (no protected endpoints exist yet) — no violation, nothing to secure yet | PASS |
| IV. Fixed Project Structure | Directory layout below matches the constitution's mandated tree exactly | PASS |
| V. Prescribed Technology Stack | Only constitution-approved libraries are introduced (FastAPI/SQLAlchemy/asyncpg/Pytest; React/Vite/Tailwind/Axios/React Query) | PASS |
| VI. Containerized, Multi-Stage Delivery | Backend and frontend Dockerfiles are multi-stage from the start; `docker-compose.yml` orchestrates backend + frontend + postgres | PASS |
| VII. CI Quality Gates | Out of scope for this feature's implementation tasks (workflow wiring is a separate DevOps concern) but structure is compatible; flagged as a follow-up, not a violation of this scaffold | PASS (deferred, non-blocking) |
| VIII. Modern Frontend State & Data Fetching | Frontend health-status fetch goes through `frontend/src/services/` (Axios) wrapped by a React Query hook, not a raw `useEffect` fetch | PASS |

No violations requiring justification. Complexity Tracking table is not needed.

## Project Structure

### Documentation (this feature)

```text
specs/001-init-project-scaffold/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
├── contracts/           # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
backend/
├── app/
│   ├── core/            # config.py, database.py (get_async_db + engine/pool)
│   ├── models/           # SQLAlchemy models (none yet beyond scaffold)
│   ├── schemas/          # Pydantic schemas (HealthStatus response schema)
│   ├── services/         # HealthService (DB ping / status logic)
│   ├── api/v1/            # health router (thin controller)
│   └── main.py           # FastAPI app entrypoint, router registration
├── tests/
│   └── services/         # test_health_service.py
├── Dockerfile             # multi-stage: build deps -> slim runtime
└── requirements.txt

frontend/
├── src/
│   ├── components/       # HealthStatusCard (or similar) presentational component
│   ├── services/         # apiClient.js (Axios instance), healthService.js (React Query hook)
│   └── App.jsx           # landing page rendering health status
├── Dockerfile             # multi-stage: node build -> nginx serve
└── package.json

docker-compose.yml         # backend + frontend + postgres services
README.md                  # updated with local run instructions
```

**Structure Decision**: Web application layout (Option 2 from the template),
matching the constitution's fixed directory tree exactly — `backend/` and
`frontend/` as top-level siblings, orchestrated by a root `docker-compose.yml`.

## Complexity Tracking

*No Constitution Check violations — table not required.*
