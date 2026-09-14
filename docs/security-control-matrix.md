# Security-control matrix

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
| Segment internal engineering | `af-internal` is Docker-internal; only API joins it with LIN01 | Stack test and `docker network inspect af-internal` |
| Prevent LIN01 public exposure | No LIN01 `ports` entry; Nginx explicitly returns `404` for its namespace | Stack negative-route test and `docker inspect af-lin01` |
| Limit LIN01 runtime privilege | Catalogue runs as non-root `ferrowapp`; protected asset is `0640` | `docker compose ... exec lin01 id` and `stat` |
| Prepare Linux telemetry | LIN01 emits safe JSON request/catalogue events | `docker compose ... logs lin01` |
| Protect AD deployment scope | Guarded DC01/WS01 scripts require exact hostname, expected local IP, elevation, and `ferrow.local` validation | PowerShell parser and repository checks; VM validation runbook |
| Prevent AD credential commits | CSVs omit password/hash columns; scripts use secure prompts/credential dialog | `tests/test_ad_foundation.py` |
| Design AD telemetry | GPO plan specifies verified Windows/AD event sources without claiming collection | `infra/active-directory/gpo-plan.md` review |

SIEM forwarding, Windows/Linux telemetry, and detection rules remain later-phase work. Authentication, RBAC, application audit logging, and document authorization are implemented in Phase 2.
