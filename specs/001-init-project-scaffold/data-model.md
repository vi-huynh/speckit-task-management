# Phase 1 Data Model: Project Initialization (Backend & Frontend Scaffold)

This scaffold introduces no persistent business entities. The only modeled
concept is a transient status value returned by the health-check.

## Health Status

Represents the current operational state of the backend service and its
database connection at the moment it is requested. Not persisted — computed
fresh on every call.

| Field | Type | Description | Validation |
|-------|------|--------------|------------|
| `status` | string enum | Overall service status | One of `"ok"`, `"degraded"` |
| `database` | string enum | Database connectivity status | One of `"ok"`, `"unreachable"` |
| `timestamp` | datetime (ISO 8601, UTC) | When the status was computed | Required, server-generated |

**Rules**:
- `status` MUST be `"degraded"` whenever `database` is `"unreachable"` (edge
  case from spec: backend reports unhealthy rather than crashing).
- `status` MUST be `"ok"` only when `database` is also `"ok"`.

**State transitions**: None — this is a point-in-time read, not a stored
entity with a lifecycle. Each request recomputes the value.

**Relationships**: None. No other entities exist in this scaffold; future
features will introduce their own models under `backend/app/models/`.
