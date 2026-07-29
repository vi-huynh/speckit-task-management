# Phase 0 Research: User Registration & Email Verification

## Decision: Password hashing library

- **Decision**: `passlib[bcrypt]`.
- **Rationale**: The constitution mandates PyJWT for token handling but does
  not name a password-hashing library. `passlib` with the bcrypt backend is
  the de facto standard companion in FastAPI/PyJWT stacks, is well-maintained,
  and satisfies FR-017 (never store/expose plaintext passwords) without
  introducing a competing framework or ORM.
- **Alternatives considered**: Rolling a hand-written bcrypt wrapper via the
  `bcrypt` package directly — rejected, `passlib` gives a stable, audited
  `verify`/`hash` API with less room for misuse. `argon2` — reasonable, but
  bcrypt is the more established default for this stack size and needs no
  extra native build dependencies beyond what's already common in FastAPI
  images.

## Decision: Verification token format & delivery

- **Decision**: A cryptographically random, URL-safe opaque token (via
  `secrets.token_urlsafe`), persisted server-side in a `verification_tokens`
  table alongside its expiry and the account it belongs to — not a signed JWT.
- **Rationale**: The spec requires tokens to be single-use, revocable after
  use, and to support "already used" vs. "expired" vs. "invalid" as distinct
  outcomes (FR-012, FR-013, FR-014, Story 2 scenarios). A stateless JWT can't
  cheaply express "already consumed" without an additional denylist, which
  ends up being the same server-side state anyway. A DB-backed opaque token
  makes single-use enforcement trivial (delete or mark-consumed on success)
  and keeps the token itself meaningless outside the system.
- **Alternatives considered**: Signed JWT with `exp` claim — rejected as the
  primary mechanism here specifically because "already verified, link reused"
  (Story 2 Scenario 4) requires knowing whether a token was already consumed,
  which a stateless JWT cannot express without extra state. PyJWT remains the
  constitution-mandated tool for future session/auth tokens (Principle III);
  this feature's verification token is a distinct, narrower-purpose credential.

## Decision: Background email-send mechanism

- **Decision**: FastAPI's built-in `BackgroundTasks` (in-process asyncio
  task), invoked from the router after the service call returns, per FR-008/
  FR-009 (response must not wait on the send).
- **Rationale**: The spec requires the send to be "enqueued" immediately after
  persistence without delaying the response — it does not require durability
  across process restarts or retry semantics. Introducing a message broker
  (Celery/RQ/etc.) would violate constitution Principle V (prescribed stack
  has no queue technology named) and is disproportionate to the current
  scope. `BackgroundTasks` satisfies the functional requirement with zero new
  infrastructure.
- **Alternatives considered**: A real task queue (Celery + Redis) — rejected
  as scope creep; nothing in the spec requires retry-on-crash guarantees, and
  it would require a constitutional amendment to introduce new infra
  components. Deferred as a future enhancement if delivery reliability
  becomes a requirement.

## Decision: Actual email delivery

- **Decision**: The email-send step is implemented behind a small
  `EmailSender` interface within `UserService`'s collaborators, with the
  concrete transport left as a `NEEDS CLARIFICATION`-free stub (e.g.,
  logging/no-op or a single SMTP call) since the spec only requires that a
  send is *triggered* (FR-009), not which provider is used.
- **Rationale**: Spec and constitution are both silent on email provider
  choice; provider selection is an infrastructure/ops decision, not a
  functional requirement. Isolating it behind an interface keeps
  `UserService` testable (mockable in unit tests per constitution Principle
  II) and defers the real provider choice without blocking this feature.
- **Alternatives considered**: Hardcoding a specific provider SDK now —
  rejected, premature and untestable without live credentials in CI.

## Decision: Verification token expiry window

- **Decision**: 24 hours, as already recorded in spec.md's Assumptions.
- **Rationale**: Industry-standard default for email verification links;
  confirmed here as the value the `VerificationToken` model and service will
  implement.
- **Alternatives considered**: None — spec already resolved this as an
  assumption; no further research needed.

## Decision: Frontend page navigation (registration + verification)

- **Decision**: No routing library. `App.jsx` inspects
  `window.location.pathname` (`/register`, `/verify-email`, else the existing
  health-status landing view) and renders the matching component; the
  verification page reads its token from `?token=` via
  `window.location.search`.
- **Rationale**: The constitution's prescribed frontend stack (Principle V)
  names React, Vite, Tailwind, Axios, and React Query — it does not name a
  router. This feature only needs two additional, non-nested views with no
  shared layout complexity or programmatic navigation between them (the
  verification link is opened directly from an email, not navigated to from
  within the app). A router library would be a net-new capability not covered
  by the prescribed stack, and Principle V requires a constitutional
  amendment before adding a capability like that. Plain path/query inspection
  fully satisfies this feature's two static routes without that amendment.
- **Alternatives considered**: `react-router-dom` — the conventional choice
  for a larger app, but rejected here as premature for two static pages;
  revisit (and propose the constitution amendment) if a third
  page/navigation flow makes hand-rolled routing unmanageable.
