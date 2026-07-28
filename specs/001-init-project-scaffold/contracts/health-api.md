# Contract: Health Check API

## `GET /api/v1/health`

Returns the current operational status of the backend service and its
database connection. Public endpoint — no authentication required (there is
nothing to protect yet in this scaffold).

### Response `200 OK`

```json
{
  "status": "ok",
  "database": "ok",
  "timestamp": "2026-07-28T12:00:00Z"
}
```

### Response `200 OK` (degraded)

The endpoint still returns `200` even when the database is unreachable — the
service itself is up and correctly reporting; callers inspect the body to
determine health, per the spec's edge case ("backend MUST report an unhealthy
status rather than crashing").

```json
{
  "status": "degraded",
  "database": "unreachable",
  "timestamp": "2026-07-28T12:00:00Z"
}
```

### Schema

| Field | Type | Values |
|-------|------|--------|
| `status` | string | `"ok"` \| `"degraded"` |
| `database` | string | `"ok"` \| `"unreachable"` |
| `timestamp` | string (ISO 8601 UTC) | server-generated |

### Consumers

- `frontend/src/services/` Axios client + React Query hook, rendered on the
  landing page (spec FR-005, User Story 2).
- Baseline Pytest test in `backend/tests/services/` (spec FR-010).
