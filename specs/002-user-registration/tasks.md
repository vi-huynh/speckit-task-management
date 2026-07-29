---

description: "Task list for User Registration & Email Verification"
---

# Tasks: User Registration & Email Verification

**Input**: Design documents from `/specs/002-user-registration/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/auth-api.md, quickstart.md

**Tests**: Included — constitution Principle II (TDD, non-negotiable) requires backend service tests written alongside implementation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

Extends the existing web application layout: `backend/app/...`, `backend/tests/...`, `frontend/src/...`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Add the new dependency and confirm the existing scaffold is ready for this feature

- [X] T001 Add `passlib[bcrypt]` to `backend/requirements.txt` and reinstall backend dependencies (per research.md's password-hashing decision)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Data model and security primitives that every user story depends on

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 [P] Create `User` SQLAlchemy model in `backend/app/models/user.py` (email, hashed_password, first_name, last_name, company_name, status enum `pending_verification`/`active`/`invited`, created_at) per data-model.md
- [X] T003 [P] Create `VerificationToken` SQLAlchemy model in `backend/app/models/verification_token.py` (token, user_id FK, expires_at, sent_at, created_at) per data-model.md
- [X] T004 [P] Implement password hashing helpers (`hash_password`, `verify_password`) in `backend/app/core/security.py` using `passlib` bcrypt context
- [X] T005 [P] Implement verification-token helpers (`generate_token`, `is_token_valid`) in `backend/app/core/security.py` using `secrets.token_urlsafe` and the 24h expiry window from research.md
- [X] T006 [P] Create `RegisterRequest`, `RegisterResponse`, `VerifyEmailRequest`, `VerifyEmailResponse` Pydantic schemas in `backend/app/schemas/auth.py` per contracts/auth-api.md (email format validation, password min-length/special-char pattern on `RegisterRequest`)

**Checkpoint**: Models, hashing, and token primitives exist — user story implementation can now begin.

---

## Phase 3: User Story 1 - Register a new account (Priority: P1) 🎯 MVP

**Goal**: An unauthenticated visitor can submit registration details and receive a persisted `pending_verification` account plus a triggered verification email, with all validation and duplicate-email handling enforced.

**Independent Test**: `POST /api/v1/auth/register` with a valid payload returns `201` with `status: "pending_verification"`; a repeat submission with the same email returns `422` with a duplicate-email message; invalid password/email/name payloads are rejected with field-specific errors.

### Tests for User Story 1 ⚠️

- [X] T007 [P] [US1] Write failing unit tests for `UserService.register` in `backend/tests/services/test_user_service.py`: successful registration persists `pending_verification` + triggers email send; duplicate email (case-insensitive) raises a duplicate error; each password/email/name validation failure is covered

### Implementation for User Story 1

- [X] T008 [US1] Define an `EmailSender` interface/stub (log-only or single SMTP call) as a `UserService` collaborator in `backend/app/services/user_service.py`, per research.md's deferred-provider decision
- [X] T009 [US1] Implement `UserService.register` in `backend/app/services/user_service.py`: validates uniqueness (case-insensitive email), hashes the password via T004, persists the `User` (status `pending_verification`), issues a `VerificationToken` via T005, and returns the created user (depends on T002, T003, T004, T005; makes T007 pass)
- [X] T010 [US1] Implement thin `POST /api/v1/auth/register` router in `backend/app/api/v1/auth.py` that calls `UserService.register`, enqueues the verification email send via FastAPI `BackgroundTasks` (per research.md), and returns `201` with the response schema; maps duplicate-email and validation errors to `422` (depends on T006, T009; matches contracts/auth-api.md)
- [X] T011 [US1] Register the new `auth` router in `backend/app/main.py` under the `/api/v1` prefix (depends on T010)
- [X] T012 [P] [US1] Implement `authService.js` in `frontend/src/services/authService.js`: Axios call + React Query mutation `useRegister` posting to `/api/v1/auth/register` (depends on existing `apiClient.js` from feature 001)
- [X] T013 [US1] Implement `RegistrationForm.jsx` in `frontend/src/components/RegistrationForm.jsx`: form for email/password/first_name/last_name/company_name, calls `useRegister`, shows the "check your email" confirmation on success and field-level errors on `422` (depends on T012)
- [X] T014 [US1] Wire the `/register` path to `RegistrationForm` in `frontend/src/App.jsx` via `window.location.pathname` inspection, per research.md's no-router decision (depends on T013)

**Checkpoint**: Registration works end-to-end via API and browser; `pytest --cov=app/services` passes for `UserService.register`.

---

## Phase 4: User Story 2 - Verify email to activate the account (Priority: P1)

**Goal**: A holder of a valid verification token can activate their `pending_verification` account, with expired/invalid/already-used tokens handled distinctly and safely.

**Independent Test**: `POST /api/v1/auth/verify-email` with a valid unexpired token returns `200` and flips the account to `active`; an expired token returns `410`; an unrecognized token returns `404`; re-verifying an already-active account returns `200` with an "already verified" message and no state change.

### Tests for User Story 2 ⚠️

- [X] T015 [P] [US2] Write failing unit tests for `UserService.verify_email` in `backend/tests/services/test_user_service.py`: valid token activates the account and marks the token consumed; expired token leaves status unchanged and raises an expired error; unrecognized/consumed token raises an invalid-token error; re-verifying an already-`active` account returns the idempotent "already verified" outcome without changing state

### Implementation for User Story 2

- [X] T016 [US2] Implement `UserService.verify_email` in `backend/app/services/user_service.py`: looks up the token, checks validity via T005's `is_token_valid`, transitions the `User` to `active` andsent` in one operation, or raises the appropriate expired/invalid/already-verified outcome (depends on T002, T003, T005; makes T015 pass)
- [X] T017 [US2] Implement thin `POST /api/v1/auth/verify-email` router in `backend/app/api/v1/auth.py` that calls `UserService.verify_email` and maps outcomes to `200` (activated or already-verified), `410` (expired), `404` (invalid), per contracts/auth-api.md (depends on T006, T016)
- [X] T018 [P] [US2] Implement `useVerifyEmail` React Query mutation in `frontend/src/services/authService.js`, posting to `/api/v1/auth/verify-email` (depends on T012's `apiClient` usage pattern)
- [X] T019 [US2] Implement `VerifyEmailStatus.jsx` in `frontend/src/components/VerifyEmailStatus.jsx`: reads `token` from `window.location.search`, calls `useVerifyEmail` on mount, and renders the activated / already-verified / expired / invalid message accordingly (depends on T018)
- [X] T020 [US2] Wire the `/verify-email` path to `VerifyEmailStatus` in `frontend/src/App.jsx` via the same path-inspection approach as T014 (depends on T019)

**Checkpoint**: Email verification works end-to-end via API and browser, independent of and alongside User Story 1.

---

## Phase 5: User Story 3 - Block unverified accounts from authenticated access (Priority: P2)

**Goal**: Any endpoint requiring authentication rejects `pending_verification` accounts with a clear message, and does not block `active` accounts.

**Independent Test**: Using a known `pending_verification` account, a request through `get_current_active_user` is denied with an email-confirmation message; the identical request for an `active` account is not blocked on verification grounds.

### Tests for User Story 3 ⚠️

- [X] T021 [P] [US3] Write failing unit tests for the auth-gate check (`UserService.ensure_active` or equivalent) in `backend/tests/services/test_user_service.py`: a `pending_verification` user raises the confirmation-required error; an `active` user passes through unchanged

### Implementation for User Story 3

- [X] T022 [US3] Implement the gate check (`UserService.ensure_active`) in `backend/app/services/user_service.py`: raises a `403`-mappable error for `pending_verification` accounts, no-ops for `active` accounts (depends on T002; makes T021 pass)
- [X] T023 [US3] Implement `get_current_active_user` FastAPI dependency in `backend/app/core/security.py` (or `backend/app/api/v1/dependencies.py`), composing the existing user-resolution mechanism with T022's gate check, mapping the failure to `403 Forbidden` per contracts/auth-api.md (depends on T022)

**Checkpoint**: The verification gate is available as a reusable dependency for any endpoint requiring authentication (no existing protected endpoints yet to attach it to — this task list only delivers the reusable gate itself, per spec's Independent Test framing).

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T024 [P] Confirm `backend/tests/services/` coverage reports ≥90% for `app/services/` via `pytest-cov`, including the new `user_service.py` (constitution Principle II)
- [X] T025 [P] Update root `README.md` with a brief note on the new `/api/v1/auth/register` and `/api/v1/auth/verify-email` endpoints and the `/register` / `/verify-email` frontend pages
- [X] T026 Run through `quickstart.md` end-to-end (all validation steps for US1–US3, backend and frontend) and fix any discrepancies found

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational — no dependency on other stories
- **User Story 2 (Phase 4)**: Depends on Foundational; reuses the `User`/`VerificationToken` models and token helpers from Phase 2, and the `VerificationToken` row created by US1's register flow for realistic end-to-end testing, but its own service/router/frontend tasks touch no US1 files, so it is independently implementable and testable with a token seeded directly in tests
- **User Story 3 (Phase 5)**: Depends on Foundational (needs `User.status`); independent of US1/US2 implementation files — testable directly against `User` rows in any status
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### Within Each User Story

- Tests written and failing before implementation
- Models/schemas (Foundational) before services; services before routers (Principle I: thin controllers, fat services)
- Backend endpoint before the frontend piece that calls it
- Story complete and independently checkpointed before moving to next priority

### Parallel Opportunities

- T002–T006 (Foundational) can all run in parallel — different files
- T007 (US1 test) can be written in parallel with T008 (email sender stub) before T009
- T012 (US1 frontend service) can run in parallel with backend Phase 3 tasks once T006 exists, though final validation of T013/T014 needs a running backend
- T015 (US2 test) can run in parallel with T012/T013 (US1 frontend) since different files
- T018 (US2 frontend service) can run in parallel with T016/T017 (US2 backend) for the same reason as T012
- T021 (US3 test) can run in parallel with US1/US2 frontend tasks
- T024, T025 (Polish) can run in parallel

---

## Parallel Example: Foundational Phase

```bash
Task: "Create User SQLAlchemy model in backend/app/models/user.py"
Task: "Create VerificationToken SQLAlchemy model in backend/app/models/verification_token.py"
Task: "Implement password hashing helpers in backend/app/core/security.py"
Task: "Implement verification-token helpers in backend/app/core/security.py"
Task: "Create Pydantic schemas in backend/app/schemas/auth.py"
```

## Parallel Example: User Story 1

```bash
Task: "Write failing unit tests for UserService.register in backend/tests/services/test_user_service.py"
Task: "Implement authService.js useRegister mutation in frontend/src/services/authService.js"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: register via curl and via `/register` in the browser; confirm duplicate-email and validation-error paths
5. Demo registration as MVP (verification still pending in a later increment)

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Validate independently → Registration MVP
3. Add User Story 2 → Validate independently (activate via token, re-open link) → Full sign-up loop demo
4. Add User Story 3 → Validate independently (gate blocks pending, allows active) → Guardrail ready for future protected endpoints
5. Polish (Phase 6) → coverage confirmed, docs updated, quickstart verified

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Verify T007/T015/T021 fail before implementing their corresponding services (TDD per constitution Principle II)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- No frontend router library is introduced (research.md); `App.jsx` path-inspection is intentional, not a shortcut
- User Story 3's gate (`get_current_active_user`) has no existing protected endpoint to attach to yet in this codebase — it is delivered as a ready-to-use dependency for the next feature that adds one
