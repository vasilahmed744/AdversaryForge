# Phase 3 security scenario framework

Phase 3 adds controlled Web/API validation scenarios to the secure Phase 2 baseline. These scenarios exist only for an explicitly configured, isolated AdversaryForge lab. They are disabled by default, do not target external systems, and do not contain credentials, secrets, document contents, exploitation automation, or destructive actions.

## Operator controls

Scenario state is read only from environment variables when the API process starts. There is no browser control, API toggle, or persistent setting that can enable a scenario. All values default to `false` in `.env.example` and Docker Compose.

| Scenario | Environment variable | Secure default |
| --- | --- | --- |
| API-001 | `AF_SCENARIO_API_001` | `false` |
| API-002 | `AF_SCENARIO_API_002` | `false` |
| CONFIG-001 | `AF_SCENARIO_CONFIG_001` | `false` |
| WEB-001 | `AF_SCENARIO_WEB_001` | `false` |

To enable one scenario only in the local lab, set its variable in your ignored `.env` file and recreate the API service:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml up -d
```

Remove the value or set it to `false`, then run the same command to restore the secure baseline. `GET /api/admin/scenarios` provides scenario metadata and current status to an authenticated `administrator` only.

## Scenarios

### API-001 — Broken Object-Level Authorization

| Field | Detail |
| --- | --- |
| Scope | Only `GET /api/documents/{document_id}` after authentication |
| Root cause | A legacy document-detail handler bypasses the shared object authorization helper |
| Impact | A user who knows a synthetic document ID can receive otherwise unauthorized document metadata |
| CWE / OWASP | CWE-639; OWASP API1:2023 Broken Object Level Authorization |
| MITRE ATT&CK | T1213, Data from Information Repositories |
| Telemetry | `scenario_access_granted` audit event with `scenario_id=API-001` |
| Remediation | Enforce shared object-level authorization on every retrieval path |

The scenario does not remove authentication, alter project authorization, expose document contents, or change document-list filtering.

### API-002 — Excessive Employee Data Exposure

| Field | Detail |
| --- | --- |
| Scope | Only authenticated `GET /api/employees` response fields |
| Root cause | An internal operational response model is used for a general directory view |
| Impact | Users receive unnecessary synthetic workstream/rotation context |
| CWE / OWASP | CWE-200; OWASP API3:2023 Broken Object Property Level Authorization |
| MITRE ATT&CK | T1087, Account Discovery |
| Telemetry | `scenario_data_exposure` audit event with `scenario_id=API-002` |
| Remediation | Return minimum-data directory models and separately authorize operations data |

The added values are static synthetic metadata only. Passwords, hashes, session IDs, tokens, secrets, and document data are never included.

### CONFIG-001 — Development Configuration Disclosure

| Field | Detail |
| --- | --- |
| Scope | `GET /api/diagnostics/development` only |
| Root cause | A development diagnostics route survived deployment without access controls |
| Impact | A requester learns safe, synthetic lab service metadata and scenario identifiers |
| CWE / OWASP | CWE-200; OWASP API8:2023 Security Misconfiguration |
| MITRE ATT&CK | T1592.002, Gather Victim Host Information: Software |
| Telemetry | `scenario_configuration_disclosed` audit event with `scenario_id=CONFIG-001` |
| Remediation | Remove diagnostics from production builds or apply strict privileged access and output allowlists |

When disabled, this endpoint returns `404`. When enabled, it returns only a static allowlisted response; it never reflects actual environment variables, credentials, database configuration, network addresses, or secrets.

### WEB-001 — Verbose Authentication Errors

| Field | Detail |
| --- | --- |
| Scope | Login error wording only |
| Root cause | A legacy user-experience requirement distinguishes authentication-state failures |
| Impact | A requester can determine whether a synthetic username exists |
| CWE / OWASP | CWE-204; OWASP A07:2021 Identification and Authentication Failures |
| MITRE ATT&CK | No direct mapping asserted |
| Telemetry | `scenario_verbose_auth_error` audit event with `scenario_id=WEB-001` |
| Remediation | Use one generic response while retaining protected audit detail |

The scenario does not weaken Argon2, session handling, rate controls, or authorization.

## Validation workflow

For each scenario:

1. Confirm `GET /api/admin/scenarios` shows every scenario disabled.
2. Verify the secure behavior with `pytest -q /tests` and normal portal/API routes.
3. Enable exactly one scenario in local lab configuration and recreate the API container.
4. Execute only the scoped validation request.
5. Inspect PostgreSQL `audit_logs` and API JSON logs for the scenario ID, result, resource, actor where available, source IP, and timestamp.
6. Disable the scenario and recreate the API container.
7. Repeat the secure behavior check.

The test suite automates secure-mode and enabled-mode checks for all four scenarios. No test sends requests outside the local Compose stack.
