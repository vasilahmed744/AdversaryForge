# Phase 1 security-control matrix

| Control objective | Phase 1 implementation | Validation |
| --- | --- | --- |
| Limit public exposure | Only Nginx is host-published | `docker compose ... ps` shows no database port |
| Segment data services | `af-data` is internal; DB is absent from `af-dmz` | Compose network definition review |
| Protect test data | All names and content are synthetic | Seed-data and API review |
| Limit public data | Employee route omits private contact and auth fields | `tests/test_api.py` contract check |
| Establish service availability | Health checks on all four services | `docker compose ... ps` |
| Support operational telemetry | Nginx logs to stdout/stderr | `docker compose ... logs nginx` |
| Produce application telemetry | FastAPI emits structured, non-sensitive request events | `docker compose ... logs api` |
| Protect account credentials | Argon2 hashes; no plaintext passwords are stored or logged | Phase 2 authentication tests |
| Enforce application authorization | Server-side sessions, RBAC, project/document permission checks | Phase 2 authorization tests |
| Preserve audit evidence | Database audit events mirror safe fields to JSON logs | `GET /api/admin/audit-logs` as administrator |
| Contain intentional scenarios | Central registry, false-default environment flags, limited route scope | `GET /api/admin/scenarios` as administrator |

SIEM forwarding, Windows/Linux telemetry, and detection rules remain later-phase work. Authentication, RBAC, application audit logging, and document authorization are implemented in Phase 2.
