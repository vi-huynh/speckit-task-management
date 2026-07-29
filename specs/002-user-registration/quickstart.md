# Quickstart: User Registration & Email Verification

Validates User Stories 1–3 end-to-end once this feature is implemented.

## Prerequisites

- Backend + Postgres running (`docker compose up --build` from repo root, or
  the local venv flow in the root README).
- `jq` and `curl` available for the CLI checks below.

## Register a new account (User Story 1)

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"jane@example.com","password":"S3cur3-Pass!","first_name":"Jane","last_name":"Doe","company_name":"Acme Inc."}' | jq .
```

**Expected outcome**: `201 Created` with `status: "pending_verification"`, per
[`contracts/auth-api.md`](./contracts/auth-api.md).

Re-run the exact same request:

**Expected outcome**: `422 Unprocessable Entity`, duplicate-email message; no
second account created (spec FR-003/FR-004, SC-002).

Try a weak password:

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"weak@example.com","password":"short","first_name":"A","last_name":"B","company_name":"C"}' | jq .
```

**Expected outcome**: `422 Unprocessable Entity` identifying the password
requirement (spec FR-005, SC-003).

## Verify the email (User Story 2)

Retrieve the issued token for the test account (in local dev, read it from
the database directly or from backend logs if the email stub logs it), then:

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/verify-email \
  -H "Content-Type: application/json" \
  -d '{"token":"<paste-token-here>"}' | jq .
```

**Expected outcome**: `200 OK`, `status: "active"` (spec FR-011, SC-004).

Re-run the same request with the same token:

**Expected outcome**: `200 OK`, "already verified" message, status remains
`active` (spec FR-014, Story 2 Scenario 4).

Try an obviously invalid token:

```bash
curl -s -X POST http://localhost:8000/api/v1/auth/verify-email \
  -H "Content-Type: application/json" \
  -d '{"token":"not-a-real-token"}' | jq .
```

**Expected outcome**: `404 Not Found`, invalid-token message (spec FR-013,
SC-006).

## Confirm the access gate (User Story 3)

Using a newly registered but not-yet-verified account, attempt to reach any
endpoint protected by `get_current_active_user`.

**Expected outcome**: request is denied with a message requiring email
confirmation (spec FR-015, SC-005). After verifying that same account (as
above), the identical request MUST succeed on verification grounds (FR-016).

## Run the backend test suite

```bash
cd backend
pytest --cov=app/services --cov-report=term-missing
```

**Expected outcome**: all `test_user_service.py` cases pass; `app/services/`
coverage remains ≥90% (constitution Principle II).

## Validate the frontend registration page (User Story 1)

Open `http://localhost:5173/register` in a browser.

**Expected outcome**: a form for email, password, first name, last name, and
company name. Submitting valid values shows a "check your email" confirmation
(spec Story 1 Scenario 1). Submitting a duplicate email or a weak password
shows the corresponding inline error returned by the API, without a page
reload (fetched via `useRegister`, per `authService.js`).

## Validate the frontend verification page (User Story 2)

Open `http://localhost:5173/verify-email?token=<paste-token-here>` using a
real token from the register step above.

**Expected outcome**: the page calls `useVerifyEmail` on load and displays
"Your account has been verified." Reloading the same URL a second time shows
the idempotent "already verified" message (spec Story 2 Scenario 4) instead of
an error. Opening the page with an invalid or expired token shows the
corresponding error message instead of a blank page.
