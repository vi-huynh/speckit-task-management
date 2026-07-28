---

description: "Task list for Project Initialization (Backend & Frontend Scaffold)"
---

# Tasks: Project Initialization (Backend & Frontend Scaffold)

**Input**: Design documents from `/specs/001-init-project-scaffold/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/health-api.md, quickstart.md

**Tests**: Included — constitution Principle II (TDD, non-negotiable) and spec FR-010 both require a baseline automated test from the start.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Web application layout per plan.md: `backend/app/...`, `backend/tests/...`, `frontend/src/...`, plus root-level `docker-compose.yml`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Create the fixed top-level directory tree per plan.md: `backend/app/{core,models,schemas,services,api/v1}`, `backend/tests/services`, `frontend/src/{components,services}`, and root `docker-compose.yml`/`README.md` placeholders
- [X] T002 [P] Initialize backend Python project: `backend/requirements.txt` with fastapi, pydantic, sqlalchemy[asyncio], asyncpg, pyjwt, pytest, pytest-cov; `backend/app/main.py` FastAPI app skeleton
- [X] T003 [P] Initialize frontend Node project via Vite: `frontend/package.json` with react, tailwindcss, axios, @tanstack/react-query; base Vite config and `frontend/src/App.jsx` skeleton
- [X] T004 [P] Configure backend linting/formatting (Flake8 + Black config) in `backend/` per constitution Principle VII
- [X] T005 [P] Configure frontend linting (ESLint) in `frontend/` per constitution Principle VII

**Checkpoint**: Both apps install dependencies and boot to an empty skeleton.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T006 Implement environment/config management in `backend/app/core/config.py` (reads DB URL, host/port from environment)
- [X] T007 Implement async database session/engine and `get_async_db` dependency in `backend/app/core/database.py` using `sqlalchemy.ext.asyncio` + asyncpg, with connection pooling (constitution Principle III)
- [X] T008 Register the `api/v1` router package in `backend/app/main.py` (empty router include point for `backend/app/api/v1/__init__.py`)
- [X] T009 [P] Create the Axios API client instance in `frontend/src/services/apiClient.js`, base URL from environment/config
- [X] T010 [P] Wire TanStack React Query provider around the app in `frontend/src/main.jsx` (or `App.jsx` entry) per constitution Principle VIII

**Checkpoint**: Foundation ready — backend can connect to a DB via async session, frontend has its HTTP + query-client plumbing. User story implementation can now begin.

---

## Phase 3: User Story 1 - Bootstrap a runnable backend service (Priority: P1) 🎯 MVP

**Goal**: A developer can start the backend locally and call a health-check endpoint that confirms the service and database are alive, with logic properly layered.

**Independent Test**: Start the backend service and call `GET /api/v1/health`; response confirms service + DB health per `contracts/health-api.md`.

### Tests for User Story 1 ⚠️

- [X] T011 [P] [US1] Write failing unit test for `HealthService` in `backend/tests/services/test_health_service.py`, covering both `"ok"` and `"degraded"` (DB unreachable) cases from data-model.md

### Implementation for User Story 1

- [X] T012 [P] [US1] Create `HealthStatus` Pydantic response schema in `backend/app/schemas/health.py` (`status`, `database`, `timestamp` per data-model.md)
- [X] T013 [US1] Implement `HealthService` in `backend/app/services/health_service.py`: pings the DB via `get_async_db`, returns a `HealthStatus` (depends on T007, T012; makes T011 pass)
- [X] T014 [US1] Implement thin `GET /api/v1/health` router in `backend/app/api/v1/health.py` that calls `HealthService` only (depends on T013; matches `contracts/health-api.md`)
- [X] T015 [US1] Register the health router in `backend/app/main.py` (depends on T008, T014)
- [X] T016 [US1] Add a multi-stage `backend/Dockerfile` (build stage installs deps, slim runtime stage) per constitution Principle VI

**Checkpoint**: `docker run`/local `uvicorn` start of the backend + `curl /api/v1/health` returns a valid status; `pytest --cov=app/services` passes.

---

## Phase 4: User Story 2 - Bootstrap a runnable frontend application (Priority: P1)

**Goal**: A developer can start the frontend locally and see the live backend health status rendered on the landing page, fetched only through the service layer.

**Independent Test**: Start the frontend (with backend running) and load the landing page; it shows the live status from `GET /api/v1/health`. With the backend stopped, it shows a clear connectivity error instead of a blank page.

### Implementation for User Story 2

- [X] T017 [P] [US2] Implement `healthService.js` in `frontend/src/services/healthService.js`: a React Query hook (`useHealthStatus`) that calls the Axios client from T009 against `GET /api/v1/health` (depends on T009, T010)
- [X] T018 [US2] Implement `HealthStatusCard` presentational component in `frontend/src/components/HealthStatusCard.jsx` that renders `status`/`database`/`timestamp`, a loading state, and a connectivity-error state (edge case from spec.md)
- [X] T019 [US2] Wire `HealthStatusCard` + `useHealthStatus` into the landing page in `frontend/src/App.jsx` (depends on T017, T018)
- [X] T020 [US2] Add a multi-stage `frontend/Dockerfile` (Node build stage → Nginx serve stage) per constitution Principle VI

**Checkpoint**: With the backend running, the frontend landing page shows live health status; with the backend stopped, it shows a connectivity error. Both User Story 1 and User Story 2 work independently and together.

---

## Phase 5: User Story 3 - Bring the whole system up with one command (Priority: P2)

**Goal**: A developer can start backend, frontend, and database together with a single command, and restart cleanly.

**Independent Test**: Run the single startup command from a clean checkout; backend, frontend, and database all become available and can communicate; stop and restart succeeds with no duplicate/conflicting instances.

### Implementation for User Story 3

- [X] T021 [US3] Author root `docker-compose.yml` defining `backend`, `frontend`, and `postgres` services (env vars, port mappings, service dependency ordering `backend` → `postgres`) (depends on T016, T020)
- [X] T022 [US3] Add a named volume for Postgres data and a healthcheck for the `postgres` service in `docker-compose.yml` so `backend` waits for DB readiness (addresses edge case: DB not yet available)
- [X] T023 [US3] Document the single-command startup/shutdown flow in root `README.md` (`docker compose up --build`, `docker compose down`), referencing `quickstart.md`

**Checkpoint**: `docker compose up --build` brings up all three services from a clean checkout; `docker compose down` then `up` again succeeds without conflicts (spec SC-001, SC-004).

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T024 [P] Confirm `backend/tests/services/` coverage reports ≥90% for `app/services/` via `pytest-cov` (constitution Principle II)
- [X] T025 [P] Update root `README.md` with full local-dev instructions (prereqs, single-command start, individual service start, running backend tests)
- [ ] T026 Run through `quickstart.md` end-to-end (all validation steps for US1–US3) and fix any discrepancies found

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational — no dependency on other stories
- **User Story 2 (Phase 4)**: Depends on Foundational; functionally exercises the endpoint built in User Story 1 but its own tasks (frontend files) touch no backend files, so it can be built in parallel and validated independently once US1's endpoint exists
- **User Story 3 (Phase 5)**: Depends on both US1's `backend/Dockerfile` (T016) and US2's `frontend/Dockerfile` (T020) to compose them together
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### Within Each User Story

- Tests (US1) written and failing before implementation
- Schemas before services; services before routers (Principle I: thin controllers, fat services)
- Story complete and independently checkpointed before moving to next priority

### Parallel Opportunities

- T002, T003, T004, T005 (Setup) can all run in parallel — different files/ecosystems
- T009, T010 (Foundational, frontend) can run in parallel with T006, T007 (Foundational, backend)
- T011, T012 (US1 test + schema) can run in parallel before T013
- T017 (US2 service hook) can start in parallel with backend Phase 3 tasks once T009/T010 are done, though final validation of T019 needs a running backend
- T024, T025 (Polish) can run in parallel

---

## Parallel Example: User Story 1

```bash
# Launch US1 test + schema together (both precede the service implementation):
Task: "Write failing unit test for HealthService in backend/tests/services/test_health_service.py"
Task: "Create HealthStatus Pydantic response schema in backend/app/schemas/health.py"
```

## Parallel Example: Setup Phase

```bash
Task: "Initialize backend Python project in backend/requirements.txt and backend/app/main.py"
Task: "Initialize frontend Node project via Vite in frontend/package.json and frontend/src/App.jsx"
Task: "Configure backend linting/formatting (Flake8 + Black) in backend/"
Task: "Configure frontend linting (ESLint) in frontend/"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: `curl /api/v1/health` returns correct status; `pytest --cov=app/services` passes
5. Demo the backend health check as MVP

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Validate independently → Backend MVP
3. Add User Story 2 → Validate independently (frontend shows live/degraded status) → Full-stack demo
4. Add User Story 3 → Validate independently (single-command startup) → Local-dev-ready system
5. Polish (Phase 6) → coverage confirmed, docs complete, quickstart verified

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Verify T011 fails before implementing T013 (TDD per constitution Principle II)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- GitHub Actions CI workflow (constitution Principle VII) is intentionally out of scope for this task list — it is a separate DevOps follow-up, not required for the scaffold to run locally
