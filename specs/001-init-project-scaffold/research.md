# Phase 0 Research: Project Initialization (Backend & Frontend Scaffold)

All technical unknowns for this feature are pre-resolved by
`.specify/memory/constitution.md`, so no open research questions remain.
This document records the decisions and why they require no further
investigation.

## Decision: Backend framework & runtime

- **Decision**: FastAPI on Python 3.11+, with Pydantic v2 schemas.
- **Rationale**: Mandated by constitution Principle V (Prescribed Technology
  Stack). No alternative evaluated — introducing a different framework would
  require a constitutional amendment.
- **Alternatives considered**: None (fixed by governance).

## Decision: Database access pattern

- **Decision**: `sqlalchemy.ext.asyncio` sessions over `asyncpg`, exposed via
  a single `get_async_db` FastAPI dependency with connection pooling.
- **Rationale**: Mandated by constitution Principle III (Async-First Data &
  Security Architecture). Ensures the health-check endpoint proves the real
  connection pattern every future endpoint will use.
- **Alternatives considered**: Sync SQLAlchemy sessions — rejected, forbidden
  by governance.

## Decision: Backend layering for the health-check feature

- **Decision**: `HealthService` class in `backend/app/services/` performs the
  DB ping and assembles status; `backend/app/api/v1/` router only calls the
  service and returns its result.
- **Rationale**: Constitution Principle I (Thin Controllers, Fat Services)
  applies to all business/operational logic, including health checks.
- **Alternatives considered**: Inline DB check in the router — rejected, would
  violate Principle I on the very first endpoint in the codebase.

## Decision: Frontend framework & data fetching

- **Decision**: React via Vite, Tailwind CSS for styling, Axios instance in
  `frontend/src/services/` wrapped by TanStack React Query for the
  health-status fetch.
- **Rationale**: Mandated by constitution Principle V and Principle VIII
  (Modern Frontend State & Data Fetching). React Query gives the scaffold a
  correct pattern to copy for all future server-state fetches.
- **Alternatives considered**: Raw `useEffect`/`fetch` in `App.jsx` — rejected,
  explicitly forbidden by Principle VIII.

## Decision: Local orchestration

- **Decision**: `docker-compose.yml` at repo root defining `backend`,
  `frontend`, and `postgres` services; each app has its own multi-stage
  Dockerfile (Python slim runtime for backend; Node build + Nginx serve for
  frontend).
- **Rationale**: Mandated by constitution Principle VI (Containerized,
  Multi-Stage Delivery), and directly satisfies spec requirement FR-007 (single
  command to start the whole system) and User Story 3.
- **Alternatives considered**: Separate manual start scripts per service —
  rejected, doesn't satisfy FR-007's single-command requirement and diverges
  from the constitution's Docker Compose mandate.

## Decision: Test baseline & coverage tooling

- **Decision**: A Pytest test for `HealthService` under `backend/tests/services/`,
  with `pytest-cov` configured from the start (even though a single test won't
  yet prove the 90% gate at scale).
- **Rationale**: Constitution Principle II requires TDD and coverage tooling in
  place from day one; spec FR-010 requires the project to start "test-ready."
- **Alternatives considered**: Deferring tests until real features land —
  rejected, contradicts Principle II and FR-010 explicitly.

## Deferred / explicitly out of scope

- GitHub Actions CI workflow wiring (constitution Principle VII) is not part of
  this scaffold's implementation tasks; it is a follow-up DevOps concern noted
  in the plan's Constitution Check as non-blocking.
- JWT/OAuth2 authentication (constitution Principle III) is not implemented
  here — there are no protected endpoints yet, so there is nothing to secure.
