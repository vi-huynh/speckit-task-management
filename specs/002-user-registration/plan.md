# Implementation Plan: User Registration & Email Verification

**Branch**: `002-user-registration` | **Date**: 2026-07-29 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/002-user-registration/spec.md`

**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.

## Summary

Add account registration and email-verification to the existing backend
scaffold: a `POST /api/v1/auth/register` endpoint that validates and persists
a new `User` in `pending_verification` status, enqueues a background
verification-email job carrying a secure time-limited token, a
`POST /api/v1/auth/verify-email` endpoint that consumes that token to move the
account to `active`, and a reusable `get_current_active_user` dependency that
enforces the verification gate on any endpoint requiring authentication. All
logic (validation beyond schema shape, password hashing, token issuance/
consumption, duplicate-email handling) lives in class-based services per the
constitution; routers stay thin.

Additionally, add the frontend surface for this feature: a registration form
page and an email-verification landing page in the existing React/Vite app,
both talking to the backend endpoints above exclusively through the Axios +
TanStack React Query service layer (constitution Principle VIII) — no direct
fetches from components.

## Technical Context

**Language/Version**: Python 3.11+ (backend); JavaScript/JSX via Vite (frontend) — both existing scaffold runtimes

**Primary Dependencies**: Backend — FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), asyncpg, PyJWT, Pytest, pytest-cov, pytest-asyncio, pytest-mock (all already in `backend/requirements.txt`); adds `passlib[bcrypt]` for password hashing (constitution-compatible — PyJWT covers token *format*, but the constitution does not mandate a specific hashing library, and `passlib` is the standard companion to PyJWT-based auth stacks). Frontend — React, Tailwind CSS, Axios, TanStack React Query (all already in `frontend/package.json`); no new frontend dependency is introduced (see research.md on why a routing library is deliberately avoided)

**Storage**: PostgreSQL via the existing async SQLAlchemy session (`get_async_db`); adds a `users` table and a `verification_tokens` table

**Testing**: Backend — Pytest + pytest-asyncio + pytest-mock, `pytest-cov` gate on `app/services/` (≥90%, per constitution Principle II); an in-memory/test-scoped async session or mocked session per existing `HealthService` test pattern. Frontend — manual verification via `quickstart.md` (no frontend test framework is mandated by the constitution; consistent with feature 001's scope)

**Target Platform**: Local development via Docker Compose (existing `backend`/`frontend`/`postgres` services); no new services introduced — the verification-email job runs in-process as an asyncio background task for this feature (see research.md for why a full task-queue is out of scope)

**Project Type**: Web application (existing backend + frontend split); this plan covers both halves — the backend API (register/verify-email/gate) and the frontend pages that call it

**Performance Goals**: Registration response returned in under 2 seconds (spec SC-001), independent of email-send latency (FR-008 requires the response not to wait on the send)

**Constraints**: Must follow constitution Principles I–VIII; verification tokens must be single-use and time-limited (24h per spec Assumptions); passwords must never be stored or logged in plaintext (FR-017); frontend must route all backend calls through the Axios + React Query service layer (Principle VIII)

**Scale/Scope**: Single `users` table and its `verification_tokens` companion; three new backend service methods (register, verify, and the auth-gate check); two new frontend pages (registration form, verification landing page) with no new frontend dependencies; no multi-tenant or bulk-operation concerns

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Gate | Status |
|-----------|------|--------|
| I. Thin Controllers, Fat Services | All registration/verification/gate logic lives in `UserService` under `backend/app/services/`; `api/v1/auth.py` router only parses requests, calls the service, and shapes HTTP responses | PASS |
| II. TDD (non-negotiable) | Tests for `UserService.register`, `.verify_email`, and the auth-gate check are written alongside implementation, covering happy + unhappy paths from the spec's acceptance scenarios; coverage tooling already configured | PASS |
| III. Async-First Data & Security | All DB access through `get_async_db`; this feature is the first to actually need PyJWT/OAuth2-style token handling — verification tokens (not full JWT session auth) are introduced here, laying groundwork for the `get_current_user` dependency mandated by the constitution | PASS |
| IV. Fixed Project Structure | New files land in the existing `backend/app/{models,schemas,services,api/v1}` and `backend/tests/services` directories — no new top-level structure | PASS |
| V. Prescribed Technology Stack | Uses only already-approved backend libraries plus `passlib[bcrypt]` for password hashing, a standard, narrowly-scoped addition (not a competing framework/ORM/etc.) | PASS (see research.md for justification) |
| VI. Containerized, Multi-Stage Delivery | No Dockerfile changes needed; new dependency added to `backend/requirements.txt`, picked up by the existing multi-stage build | PASS |
| VII. CI Quality Gates | No workflow exists yet in this repo (flagged as deferred in feature 001); this feature does not block on it but remains compatible (lint-clean, tested, coverable) | PASS (deferred, non-blocking) |
| VIII. Modern Frontend State & Data Fetching | Registration and verification calls go through `frontend/src/services/authService.js` (Axios) wrapped in React Query mutations (`useRegister`, `useVerifyEmail`); components never call Axios directly | PASS |

No violations requiring justification. Complexity Tracking table is not needed.

## Project Structure

### Documentation (this feature)

```text
specs/002-user-registration/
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
│   ├── core/
│   │   └── security.py        # NEW: password hashing + verification-token generation/validation helpers
│   ├── models/
│   │   ├── user.py             # NEW: User SQLAlchemy model (status enum: pending_verification/active/invited)
│   │   └── verification_token.py  # NEW: VerificationToken SQLAlchemy model
│   ├── schemas/
│   │   └── auth.py             # NEW: RegisterRequest, RegisterResponse, VerifyEmailRequest/Response schemas
│   ├── services/
│   │   └── user_service.py     # NEW: UserService (register, verify_email, ensure_active — the auth gate check)
│   ├── api/v1/
│   │   └── auth.py             # NEW: POST /register, POST /verify-email routers (thin)
│   └── main.py                 # MODIFIED: register the new auth router
├── tests/
│   └── services/
│       └── test_user_service.py  # NEW: unit tests for UserService
└── requirements.txt             # MODIFIED: add passlib[bcrypt]

frontend/
├── src/
│   ├── services/
│   │   └── authService.js       # NEW: Axios calls + React Query mutations (useRegister, useVerifyEmail)
│   ├── components/
│   │   ├── RegistrationForm.jsx # NEW: registration form (email/password/first/last/company), calls useRegister
│   │   └── VerifyEmailStatus.jsx # NEW: reads ?token= from the URL, calls useVerifyEmail, shows result
│   └── App.jsx                   # MODIFIED: route between health/register/verify-email views by
│                                  # window.location.pathname (no router library — see research.md)
```

**Structure Decision**: Extends the existing web-application layout from
feature 001 — no new top-level directories. All additions slot into the
already-established `backend/app/{core,models,schemas,services,api/v1}` and
`frontend/src/{components,services}` trees.

## Complexity Tracking

*No Constitution Check violations — table not required.*
