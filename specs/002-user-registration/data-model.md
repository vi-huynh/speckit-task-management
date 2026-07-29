# Phase 1 Data Model: User Registration & Email Verification

## User

Represents a registrant on the platform.

| Field | Type | Description | Validation / Rules |
|-------|------|--------------|---------------------|
| `id` | UUID (or integer, per project convention) | Primary key | Server-generated |
| `email` | string | Unique account identifier | Stored lowercase for case-insensitive uniqueness (FR-003); unique index on the lowercased value; valid email format enforced at the schema layer (FR-002) |
| `hashed_password` | string | Securely hashed password | Never the plaintext value (FR-017); produced via `passlib` bcrypt hash |
| `first_name` | string | Given name | Non-empty after trim, sanitized (FR-006) |
| `last_name` | string | Family name | Non-empty after trim, sanitized (FR-006) |
| `company_name` | string | Registrant's company | Non-empty after trim, sanitized (FR-006) |
| `status` | enum: `pending_verification` \| `active` \| `invited` | Account lifecycle state | Defaults to `pending_verification` on creation (FR-007); becomes `active` only via successful verification (FR-011); `invited` is never set by this feature (FR-010) |
| `created_at` | datetime (UTC) | Record creation timestamp | Server-generated |

**Rules**:
- `email` uniqueness is enforced case-insensitively regardless of `status`
  (FR-003) — a `pending_verification`, `active`, or `invited` row with the
  same lowercased email all count as a duplicate.
- `status` transitions: `pending_verification` → `active` (one-way, via
  verification). No transition into or out of `invited` occurs in this
  feature.

## VerificationToken

Represents a secure, time-limited, single-use credential proving control of
the registered email address.

| Field | Type | Description | Validation / Rules |
|-------|------|--------------|---------------------|
| `id` | UUID (or integer) | Primary key | Server-generated |
| `token` | string | Opaque, URL-safe random value | Generated via `secrets.token_urlsafe`; unique index; never derived from user-guessable data |
| `user_id` | FK → User.id | Account this token verifies | Required |
| `expires_at` | datetime (UTC) | Expiration point | Set to `created_at + 24h` at issuance (per spec Assumptions) |
| `consumed_at` | datetime (UTC), nullable | When the token was successfully used | `NULL` until first successful verification; set exactly once (enforces single-use, FR-013/FR-014) |
| `created_at` | datetime (UTC) | Issuance timestamp | Server-generated |

**Rules**:
- A token is **valid** only if `consumed_at IS NULL` and `now < expires_at`.
- Verifying with a valid token sets `consumed_at = now` and transitions the
  associated `User.status` to `active` in the same operation (FR-011).
- Verifying with an expired, already-consumed, or unrecognized token string
  changes nothing (FR-012, FR-013) except returning the appropriate error —
  **except** when the associated user is already `active` and the token was
  the one that activated them, which returns the "already verified" non-error
  outcome instead (FR-014, Story 2 Scenario 4).
- One `User` may have at most one *currently valid* (unconsumed, unexpired)
  token at a time in this feature's scope (only issued once, at registration —
  resend flow is out of scope per spec Assumptions).

**Relationships**: `VerificationToken.user_id` → `User.id` (many tokens may
exist historically per user across the system's lifetime, but this feature
only ever issues one per registration).
