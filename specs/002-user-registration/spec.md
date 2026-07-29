# Feature Specification: User Registration & Email Verification

**Feature Branch**: `002-user-registration`

**Created**: 2026-07-29

**Status**: Draft

**Input**: User description: "User Registration & Email Verification — an unauthenticated user registers
with email, password, first name, last name, and company name; account starts
`pending_verification`; a verification email with a secure time-sensitive token
is sent; verifying the token activates the account (`active`); duplicate emails
are rejected explicitly; unverified accounts are blocked from authenticated
access; registration returns 201 immediately so the UI can show a 'check your
email' screen."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Register a new account (Priority: P1)

An unauthenticated visitor submits their email, password, first name, last
name, and company name to create an account, so they can be sent a
verification email and later gain access to the platform.

**Why this priority**: This is the entry point to the entire feature — without
account creation, there is nothing to verify or activate. It is the minimum
slice that delivers value on its own (a persisted account and a triggered
verification email).

**Independent Test**: Can be fully tested by submitting a valid registration
payload and confirming: the response is a successful creation response, the
account is persisted in `pending_verification` status, and a verification
email send was triggered — without needing the verification step to exist yet.

**Acceptance Scenarios**:

1. **Given** no account exists for `jane@example.com`, **When** the visitor
   submits a registration with a valid email, a valid password, first name,
   last name, and company name, **Then** the system creates the account with
   status `pending_verification`, returns a success response immediately, and
   the UI can redirect to a "check your email" confirmation screen.
2. **Given** an account with `jane@example.com` already exists in any status,
   **When** a visitor submits a registration with that same email (regardless
   of letter case), **Then** the system rejects the request with an explicit
   validation error stating the email is already in use, and no new account or
   verification email is created.
3. **Given** a visitor submits a password shorter than 8 characters or without
   at least one special character, **When** the registration is submitted,
   **Then** the system rejects the request with a validation error identifying
   the password requirement that was not met, and no account is created.
4. **Given** a visitor submits an invalid email format, **When** the
   registration is submitted, **Then** the system rejects the request with a
   validation error identifying the email as invalid, and no account is
   created.
5. **Given** a visitor submits a registration with an empty or whitespace-only
   first name, last name, or company name, **When** the registration is
   submitted, **Then** the system rejects the request with a validation error
   identifying which field is missing, and no account is created.
6. **Given** a visitor successfully registers, **When** the account record is
   persisted, **Then** a background job to send a verification email
   (containing a secure, time-sensitive verification token) is enqueued
   immediately after persistence, without delaying the registration response.

---

### User Story 2 - Verify email to activate the account (Priority: P1)

A newly registered user, holding the verification link sent to their email,
opens it so their account becomes `active` and they can access the platform.

**Why this priority**: Verification is what turns a registration into a usable
account. Together with Story 1, it completes the minimum end-to-end journey
("sign up" → "confirm" → "usable account"); without it, every registered user
would be permanently locked out.

**Independent Test**: Can be fully tested by taking a known valid verification
token for a `pending_verification` account and confirming the account status
becomes `active` — independent of how the token was originally delivered.

**Acceptance Scenarios**:

1. **Given** a `pending_verification` account with a valid, unexpired
   verification token, **When** the user opens the verification link,
   **Then** the account status changes to `active` and the user is informed
   their account is now usable.
2. **Given** a verification token that has expired, **When** the user opens
   the verification link, **Then** the system rejects the attempt with a clear
   "link expired" message and the account remains `pending_verification`.
3. **Given** a verification token that does not match any pending account
   (invalid or already used), **When** the link is opened, **Then** the system
   rejects the attempt with a clear invalid-token message and no account
   status changes.
4. **Given** an account that is already `active`, **When** its original
   verification link is opened again, **Then** the system informs the user the
   account is already verified, without error, and the status remains
   `active`.

---

### User Story 3 - Block unverified accounts from authenticated access (Priority: P2)

A user who registered but has not yet verified their email attempts to log in
or reach a feature that requires authentication, so the system must stop them
and clearly explain that email confirmation is required first.

**Why this priority**: This is a protective guardrail on top of Stories 1 and
2 — registration and verification already work correctly without it, but
without this gate, unverified accounts could reach protected functionality,
undermining the purpose of verification.

**Independent Test**: Can be fully tested by attempting authenticated access
with a known `pending_verification` account's credentials and confirming
access is refused with a message that directs the user to confirm their email
— independent of the registration or verification flows themselves.

**Acceptance Scenarios**:

1. **Given** an account in `pending_verification` status, **When** the user
   attempts to log in or access a protected feature, **Then** the system
   denies access and returns a clear message stating that email confirmation
   is required.
2. **Given** an account in `active` status, **When** the user attempts to log
   in or access a protected feature, **Then** the system does not block them
   on verification grounds (this scenario only confirms the gate does not
   over-trigger; general login success/failure is out of scope here).

---

### Edge Cases

- What happens when the same email is submitted twice in rapid succession
  (race condition)? The system MUST ensure only one account is ever created
  per unique email; the second concurrent submission MUST receive the
  duplicate-email error, not create a second record.
- What happens when a verification email fails to send after the account is
  created? The account MUST remain persisted in `pending_verification`; the
  send failure must not roll back or fail the registration response, since the
  response was already returned before the send was attempted.
- What happens when a user requests a new verification email while an
  unexpired one already exists? Out of scope for this feature — resending
  verification emails is a separate capability (see Assumptions).
- What happens to an `invited` account if the invited person tries to register
  independently with the same email via this flow? It MUST be treated the same
  as any existing account — rejected as a duplicate email — since account
  creation via invitation is a separate, out-of-scope workflow for this
  feature.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow an unauthenticated visitor to submit a
  registration request containing email, password, first name, last name, and
  company name.
- **FR-002**: The system MUST validate that the submitted email is in a valid
  email format before accepting a registration.
- **FR-003**: The system MUST treat email as the unique, case-insensitive
  identifier for an account, and MUST reject a registration whose email
  (case-insensitively) already exists in the system, in any account status.
- **FR-004**: The system MUST return an explicit, unambiguous validation error
  when a registration is rejected for a duplicate email, clearly stating the
  email is already in use. The system MUST NOT silently succeed or fabricate a
  success response for a duplicate email.
- **FR-005**: The system MUST validate that the submitted password is at least
  8 characters long and contains at least one special character from the set
  `!@#$%^&*()_+-=[]{}|;:,.<>?`, rejecting registrations that do not meet this
  rule with a validation error identifying the unmet requirement.
- **FR-006**: The system MUST validate that first name, last name, and company
  name are each non-empty (after trimming whitespace) and sanitized of
  extraneous/unsafe characters, rejecting registrations with a validation
  error identifying the invalid field(s) when this is not met.
- **FR-007**: Upon successful validation, the system MUST persist a new
  account with status `pending_verification`.
- **FR-008**: The system MUST immediately return a successful creation
  response once the account record is persisted, without waiting for the
  verification email to be sent.
- **FR-009**: Immediately after persisting the new account, the system MUST
  enqueue an asynchronous job to send a verification email containing a
  secure, time-sensitive verification token to the registered email address.
- **FR-010**: The system MUST support an account lifecycle with exactly three
  statuses: `pending_verification` (initial state on registration),
  `active` (after successful email verification), and `invited` (reserved for
  a separate invitation workflow; no action in this feature creates or targets
  this status).
- **FR-011**: The system MUST transition an account from `pending_verification`
  to `active` when its verification token is confirmed valid and unexpired.
- **FR-012**: The system MUST reject verification attempts using an expired
  token with a clear message indicating the link has expired, and MUST NOT
  change the account's status in that case.
- **FR-013**: The system MUST reject verification attempts using a token that
  does not correspond to any pending account (invalid, unrecognized, or
  already consumed) with a clear invalid-token message, and MUST NOT change
  any account's status in that case.
- **FR-014**: The system MUST treat a repeat verification attempt against an
  already-`active` account as a non-error, informing the user their account is
  already verified.
- **FR-015**: The system MUST block accounts in `pending_verification` status
  from logging in or accessing any feature that requires authentication,
  returning a clear message that email confirmation is required.
- **FR-016**: The system MUST NOT apply the verification gate (FR-015) to
  accounts in `active` status.
- **FR-017**: The system MUST store account passwords in a way that never
  exposes the original plaintext value, consistent with standard secure
  credential storage practice.

### Key Entities

- **User Account**: Represents a registrant on the platform. Key attributes:
  unique case-insensitive email, securely stored password, first name, last
  name, company name, and a lifecycle status (`pending_verification`,
  `active`, or `invited`). An account is created by this feature's
  registration action and transitioned to `active` by its verification action.
- **Verification Token**: Represents a secure, time-sensitive credential
  issued to a `pending_verification` account that proves the registrant
  controls the registered email address. Key attributes: the token value
  itself, the account it belongs to, and an expiration point after which it
  can no longer be used to activate the account.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of registration submissions with valid data result in an
  account persisted as `pending_verification` and a visible "check your email"
  confirmation to the user, with the confirmation appearing in under 2 seconds
  of submission.
- **SC-002**: 100% of registration submissions using an email already in the
  system are rejected with a clear, specific "email already in use" message,
  and 0% result in a duplicate account being created.
- **SC-003**: 100% of registration submissions violating the password or
  required-field rules are rejected with a message identifying exactly which
  requirement was not met.
- **SC-004**: A user who clicks a valid, unexpired verification link reaches
  an active, usable account in a single step, with no additional manual
  intervention.
- **SC-005**: 100% of authentication attempts by accounts that have not
  completed email verification are blocked, with a message directing the user
  to confirm their email — 0% of unverified accounts reach authenticated
  features.
- **SC-006**: 100% of verification attempts using an expired or invalid token
  are rejected without altering any account's status.

## Assumptions

- Verification tokens expire 24 hours after issuance; this is a reasonable
  industry-standard default since no specific expiration window was provided.
- Requesting a new/replacement verification email (resend flow) is a separate
  feature and out of scope here — this spec covers only the initial send
  triggered at registration.
- The `invited` account status is defined in the lifecycle for schema
  completeness per the source requirements, but no action in this feature
  creates, reads, or transitions accounts into or out of `invited` — that
  belongs to a separate invitation-workflow feature.
- "Sanitized" for first name, last name, and company name means trimmed of
  leading/trailing whitespace and stripped of characters that are unsafe for
  storage/display (e.g., control characters); it does not impose a specific
  character set restriction beyond that.
- The actual login/session mechanism (how a user proves identity on
  subsequent requests) is a separate, existing or future feature; this spec
  only defines that the verification gate must block unverified accounts
  wherever authentication is enforced.
- Standard secure password storage practice is assumed (never persisting or
  transmitting plaintext passwords) without prescribing a specific algorithm,
  since that is an implementation detail out of scope for this specification.
