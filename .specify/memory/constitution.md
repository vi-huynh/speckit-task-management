<!--
Sync Impact Report
- Version change: 1.0.0 → 1.1.0
- Modified principles: N/A (no existing principle redefined)
- Added sections:
  - Principle VIII. Modern Frontend State & Data Fetching (React Query / Axios
    service-layer discipline)
  - Principle V amended to reference React Query as a required frontend dependency
  - Governance compliance-review list amended to include Principle VIII
- Removed sections: None
- Templates requiring updates:
  - ✅ .specify/templates/plan-template.md (Constitution Check gate reads this file dynamically; no edits required)
  - ✅ .specify/templates/spec-template.md (no constitution-specific hardcoded references found)
  - ✅ .specify/templates/tasks-template.md (task categories remain compatible: setup/tests/core/integration/polish)
  - ✅ .claude/skills/ command files (no agent-specific naming found requiring change)
- Follow-up TODOs: None
-->

# Task Management Platform Constitution

## Core Principles

### I. Layered Architecture: Thin Controllers, Fat Services
API routers (`backend/app/api/v1/`) MUST be limited to request parsing, dependency
injection, response shaping, and delegation to the service layer. Routers MUST NOT
contain business logic, calculation logic, or direct SQLAlchemy queries/transactions.
All business operations, validation logic beyond schema shape, and database
transactions MUST live in class-based services within `backend/app/services/`.
Pydantic v2 schemas (`backend/app/schemas/`) define request/response contracts;
SQLAlchemy 2.0 models (`backend/app/models/`) define persistence structures only —
neither layer may contain business rules.

**Rationale**: Separating transport concerns from business logic keeps endpoints
testable in isolation, allows services to be reused across routers/CLI/background
jobs, and prevents logic sprawl into the HTTP layer.

### II. Test-Driven Development (NON-NEGOTIABLE)
Test cases (happy and unhappy paths) MUST be written before or alongside the
functional code they verify — implementation MUST NOT be considered complete until
its corresponding tests exist and pass. The `backend/app/services/` layer MUST
maintain a minimum of 90% code coverage as measured by `pytest-cov`; a CI build
failing this threshold MUST block merge. Tests MUST isolate state using
`pytest-mock` or an async test database (in-memory SQLite or a disposable Postgres
test container) — tests MUST NOT depend on shared, mutable external state.

**Rationale**: TDD and enforced coverage on the business-logic layer catch
regressions where they are most costly (calculation and transaction logic) and
keep the test suite deterministic and parallelizable.

### III. Async-First Data & Security Architecture
All database access MUST use asynchronous SQLAlchemy 2.0 sessions
(`sqlalchemy.ext.asyncio`) over the `asyncpg` PostgreSQL driver, obtained through a
single `get_async_db` FastAPI dependency with connection pooling. Authentication
MUST implement the OAuth2 password bearer flow with PyJWT; issued JWTs MUST contain
`sub` (user id) and `exp` claims. Protected endpoints MUST enforce authorization via
a `get_current_user` dependency — no endpoint may re-implement token validation
inline.

**Rationale**: A single async session dependency and a single auth dependency
prevent connection leaks and inconsistent security enforcement across endpoints.

### IV. Fixed Project Structure
The repository MUST follow this top-level layout; new code MUST be placed in the
matching directory rather than introducing parallel structures:

```text
/root
  ├── .github/workflows/        # CI/CD pipelines
  ├── backend/
  │    ├── app/
  │    │    ├── core/           # Config, security (JWT), DB session
  │    │    ├── models/         # SQLAlchemy models
  │    │    ├── schemas/        # Pydantic request/response schemas
  │    │    ├── services/       # Business logic (Fat Services)
  │    │    ├── api/v1/         # FastAPI routers (Thin Controllers)
  │    │    └── main.py
  │    ├── tests/                # Pytest suite, arranged by flow/feature
  │    ├── Dockerfile
  │    └── requirements.txt
  ├── frontend/
  │    ├── src/
  │    │    ├── components/     # Reusable UI elements
  │    │    ├── services/       # Axios API client instances
  │    │    └── App.jsx
  │    ├── Dockerfile
  │    └── package.json
  ├── docker-compose.yml
  └── README.md
```

**Rationale**: A predictable, versioned-controlled layout lets contributors and
generated code locate the correct home for new logic without re-deriving
conventions per feature.

### V. Prescribed Technology Stack
Backend code MUST target Python 3.11+ using FastAPI, Pydantic v2, SQLAlchemy 2.0
(async), `asyncpg`, PyJWT, and Pytest. Frontend code MUST use ReactJS via Vite,
Tailwind CSS for styling, Axios for HTTP calls, and TanStack React Query for
server-state management (see Principle VIII). Infrastructure MUST use Docker,
Docker Compose, and GitHub Actions. Introducing an alternative library that
duplicates a capability already covered by this stack (e.g., a second HTTP client,
a second ORM, a second CSS framework) requires an amendment to this constitution
before adoption.

**Rationale**: A fixed, narrow stack keeps generated code, dependency audits, and
onboarding consistent, and avoids silent stack drift across features.

### VI. Containerized, Multi-Stage Delivery
The backend Dockerfile MUST use a multi-stage build producing a size-optimized
Python image. The frontend Dockerfile MUST use a multi-stage build: a Node.js
stage to build static assets and an Nginx stage to serve them in production.
`docker-compose.yml` MUST orchestrate local development with independent
`backend`, `frontend`, and `postgres` services.

**Rationale**: Multi-stage builds keep production images minimal and reproducible,
and a shared compose file gives every contributor an identical local environment.

### VII. Continuous Integration Quality Gates
Every pull request targeting `develop` or `main` MUST trigger a GitHub Actions
workflow that: (1) lints backend code with Flake8/Black and frontend code with
ESLint, (2) builds both Docker images to confirm they compile/build cleanly, and
(3) runs the Pytest suite and fails the build if `app/services/` coverage falls
below 90%. A PR MUST NOT be merged while any of these checks are failing.

**Rationale**: Automating lint, build, and coverage checks on every PR is the only
way to keep Principle II and Principle VII enforceable at scale rather than
aspirational.

### VIII. Modern Frontend State & Data Fetching
Frontend server-state (data fetched from the backend API) MUST be managed through a
dedicated data-fetching layer rather than ad hoc `useEffect`/`useState` fetch logic.
All HTTP calls MUST go through the Axios service layer defined in `frontend/src/services/`
(per Principle IV), and MUST be consumed via a caching/synchronization library such as
TanStack React Query — component code MUST NOT call Axios directly. Client-only UI state
(form inputs, toggles, local view state) MAY continue to use React's built-in state
(`useState`/`useReducer`/Context) and MUST NOT be routed through the server-state layer.

**Rationale**: Separating server state (cached, revalidated, shared across components)
from client state (ephemeral, component-local) avoids duplicate fetch logic, stale-data
bugs, and manual loading/error-state boilerplate scattered across components.

## Development Workflow & Git Branching

This project follows Git Flow:

- **main**: Production-ready code only, tagged by release version (e.g., `v1.0.0`).
  Direct commits are prohibited; changes arrive via `release/*` or `hotfix/*` merges.
- **develop**: Integration branch for features; the default target for daily
  development and the base for new `feature/*` branches.
- **feature/***: Branched from `develop` for a specific task/ticket; merged back to
  `develop` exclusively via Pull Request (no direct pushes to `develop`).
- **release/***: Branched from `develop` to prepare a production release; only
  bug fixes are permitted on release branches, no new features.
- **hotfix/***: Branched directly from `main` for urgent production fixes; MUST be
  merged back into both `main` and `develop`.

All merges into `develop` or `main` MUST go through a Pull Request that passes the
CI quality gates defined in Principle VII.

## Governance

This constitution supersedes all other project practices, style guides, and ad hoc
conventions. Where this document and any other project documentation conflict,
this constitution governs.

**Amendment procedure**: Amendments are proposed via a PR modifying this file. The
PR description MUST state the semantic version bump and rationale (see versioning
policy below) and MUST identify any dependent templates or command files requiring
synchronized updates (plan/spec/tasks templates, CI workflows, README). An
amendment is ratified once merged to `main`.

**Versioning policy** (semantic versioning applied to governance):
- **MAJOR**: Backward-incompatible removal or redefinition of a principle
  (e.g., dropping the async-only data access rule, changing the branching model).
- **MINOR**: A new principle or section is added, or existing guidance is
  materially expanded (e.g., adding a new mandatory quality gate).
- **PATCH**: Clarifications, wording fixes, typo corrections, or non-semantic
  refinements that do not change enforced behavior.

**Compliance review**: Every PR MUST be checked against this constitution before
merge — specifically the layered-architecture rule (Principle I), test coverage
threshold (Principle II), async/auth dependency usage (Principle III), directory
placement (Principle IV), stack constraints (Principle V), Docker build shape
(Principle VI), CI gate results (Principle VII), and frontend state/data-fetching
discipline (Principle VIII). Any deviation MUST be justified in the PR description
or rejected. Complexity or exceptions that cannot be justified against these
principles MUST be simplified before merge.

**Version**: 1.1.0 | **Ratified**: 2026-07-28 | **Last Amended**: 2026-07-28
