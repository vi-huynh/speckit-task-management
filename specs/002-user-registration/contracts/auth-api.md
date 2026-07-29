# Contract: Registration & Email Verification API

## `POST /api/v1/auth/register`

Registers a new account. Public endpoint — no authentication required.

### Request

```json
{
  "email": "jane@example.com",
  "password": "S3cur3-Pass!",
  "first_name": "Jane",
  "last_name": "Doe",
  "company_name": "Acme Inc."
}
```

### Response `201 Created`

```json
{
  "id": "b1f3e2b0-...",
  "email": "jane@example.com",
  "status": "pending_verification"
}
```

Returned immediately once the account record is persisted (FR-008); the
verification email send is enqueued as a background task and does not delay
this response (FR-009).

### Response `422 Unprocessable Entity` — duplicate email

```json
{
  "detail": "An account with this email already exists."
}
```

### Response `422 Unprocessable Entity` — validation failure

```json
{
  "detail": [
    { "field": "password", "message": "Password must be at least 8 characters and include a special character." }
  ]
}
```

Returned for invalid email format, password rule violations, or empty/
whitespace `first_name`/`last_name`/`company_name` (FR-002, FR-005, FR-006).

---

## `POST /api/v1/auth/verify-email`

Consumes a verification token to activate the account. Public endpoint — no
authentication required (the token itself is the credential).

### Request

```json
{
  "token": "xK9f...opaque-url-safe-token"
}
```

### Response `200 OK` — newly activated

```json
{
  "status": "active",
  "message": "Your account has been verified."
}
```

### Response `200 OK` — already verified (idempotent re-open of the link)

```json
{
  "status": "active",
  "message": "Your account was already verified."
}
```

### Response `410 Gone` — expired token

```json
{
  "detail": "This verification link has expired."
}
```

### Response `404 Not Found` — invalid/unrecognized token

```json
{
  "detail": "This verification link is invalid."
}
```

### Consumers

- `UserService.register` / `UserService.verify_email` (backend/app/services/user_service.py)
- Baseline Pytest tests in `backend/tests/services/test_user_service.py`

---

## Authenticated-access gate (cross-cutting, not a new endpoint)

Any existing or future endpoint that requires authentication MUST depend on
`get_current_active_user` (backend/app/core/security.py or api dependency
module), which:

1. Resolves the current user (mechanism reused from whatever session/JWT
   dependency already authenticates the request — out of scope to define
   here per spec Assumptions).
2. Rejects with `403 Forbidden` and a message requiring email confirmation if
   `user.status == "pending_verification"` (FR-015).
3. Passes through unchanged if `user.status == "active"` (FR-016).
