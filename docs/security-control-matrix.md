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

Authentication, RBAC, API audit logging, SIEM forwarding, and document authorization are planned controls for later phases and are not represented as complete in this phase.
