# Quickstart: Project Initialization (Backend & Frontend Scaffold)

Validates User Stories 1–3 end-to-end once the scaffold is implemented.

## Prerequisites

- Docker and Docker Compose installed locally.
- Repository cloned, working directory at repo root.

## Bring the whole system up (User Story 3)

```bash
docker compose up --build
```

**Expected outcome**: backend, frontend, and postgres containers all report
running/healthy, with no manual follow-up steps.

## Validate the backend (User Story 1)

```bash
curl -s http://localhost:8000/api/v1/health | jq .
```

**Expected outcome**: a JSON body matching
[`contracts/health-api.md`](./contracts/health-api.md), with `status: "ok"`
and `database: "ok"` once Postgres is reachable.

Run the baseline backend test suite:

```bash
cd backend
pytest --cov=app/services
```

**Expected outcome**: the `HealthService` test passes; coverage report runs
without error (see [`data-model.md`](./data-model.md) for the status shape it
verifies).

## Validate the frontend (User Story 2)

Open `http://localhost:5173` (or the Compose-mapped frontend port) in a
browser.

**Expected outcome**: the landing page renders and displays the live status
from `GET /api/v1/health` (fetched through the Axios + React Query service
layer, not a direct component-level fetch).

Stop the backend container and reload the frontend page.

**Expected outcome (edge case)**: the page shows a clear connectivity error
instead of a blank page or silent failure.

## Validate clean restart (User Story 3, Acceptance Scenario 2)

```bash
docker compose down
docker compose up --build
```

**Expected outcome**: all three services come back up cleanly with no
duplicate or conflicting instances, and the health check again returns `ok`.
