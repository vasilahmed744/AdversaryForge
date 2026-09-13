# Phase 2 enterprise application

Phase 2 turns the public Ferrow Dynamics foundation into a secure, database-backed internal application. It remains a secure baseline: no intentional authorization bypasses, injection paths, weak password storage, or privilege-escalation scenarios are enabled.

## Authentication architecture

Authentication uses Argon2 password hashes and opaque, random server-side sessions:

1. `POST /api/auth/login` validates a username and password against an Argon2 hash.
2. The API stores only a SHA-256 hash of a random session token in PostgreSQL, with expiry, revocation state, and source IP.
3. The raw token is placed in an HttpOnly, SameSite=Lax cookie. It is never returned in JSON or made available to JavaScript.
4. `GET /api/me` resolves the session server-side and calculates accessible data from the database.
5. `POST /api/auth/logout` revokes the server-side session and clears the cookie.

`AF_COOKIE_SECURE=false` is suitable only for the local HTTP lab. Set it to `true` behind a real TLS reverse proxy. `AF_SEED_PASSWORD` is deliberately blank by default; it creates fictional employee accounts only when supplied at local startup. It must never be committed.

## Database model and upgrades

The application owns `users`, `roles`, `departments`, `employees`, `projects`, `project_members`, `documents`, `document_permissions`, `sessions`, and `audit_logs`.

The startup migration layer adds Phase 2 columns to the existing Phase 1 PostgreSQL volume without dropping data, while SQLAlchemy creates new tables. New installations receive foreign keys, uniqueness constraints, indexes, and server-managed timestamps from the models. This small idempotent migration is intentionally appropriate for the current single-version lab; introduce Alembic before multi-environment or production-style schema promotion.

All identities, documents, names, emails, and project descriptions are synthetic. The seed set contains 25 Ferrow Dynamics employees, seven departments, seven roles, five projects, and five document records.

## RBAC and authorization

Authorization is evaluated server-side for every protected route:

| Role | Access model |
| --- | --- |
| `employee` | Profile, internal resources, assigned projects/documents |
| `engineer` | Assigned engineering/research project resources |
| `manager` | Assigned resources plus projects in the manager’s department |
| `finance`, `hr` | Internal resources and department-approved content |
| `it_admin`, `administrator` | Broad application access; `administrator` alone can review audit records |

Projects require membership, matching manager department, or an approved privileged role. Restricted documents require an internal classification, related authorized project, or explicit user/role/department permission. Browser-supplied roles and identifiers never grant access by themselves.

## API routes

| Route | Access |
| --- | --- |
| `POST /api/auth/login` | Public; sets HttpOnly session cookie |
| `POST /api/auth/logout` | Authenticated |
| `GET /api/me` | Authenticated employee |
| `GET /api/employees`, `GET /api/employees/{id}` | Authenticated internal directory |
| `GET /api/projects`, `GET /api/projects/{id}` | Authenticated and project-authorized |
| `GET /api/documents`, `GET /api/documents/{id}` | Authenticated and document-authorized |
| `GET /api/admin/audit-logs` | `administrator` only |

The original public health, company, news, departments, and limited public-directory routes remain available for Phase 1 compatibility.

## Employee portal

`/employee.html` is a same-origin Ferrow employee portal. After authentication it loads profile details, approved projects/documents, internal announcements, and the internal directory from server-authorized API endpoints. It does not store access tokens, roles, or passwords in frontend JavaScript.

## Audit logging

Authentication successes/failures, logout, authentication-required events, authorization denials, project access, and document access are written to `audit_logs` and mirrored as structured JSON logs. Events contain actor identity where available, resource metadata, result, timestamp, and source IP. Passwords, raw session tokens, query strings, headers, and request bodies are excluded.

Inspect application telemetry with:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml logs --follow api
```

## Seed and test workflow

For local accounts, supply a locally chosen value before first startup without adding it to source control:

```powershell
$secureSeed = Read-Host "Choose a local-only seed password" -AsSecureString
$env:AF_SEED_PASSWORD = [System.Net.NetworkCredential]::new('', $secureSeed).Password
docker compose --env-file .env -f infra/docker/docker-compose.yml up --build -d
```

Run all tests through the existing local Compose workflow:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api pytest -q /tests
```

The test suite creates a process-local random seed password when none is provided, and uses an internal test-only setting to refresh only its synthetic seed hashes. Through Docker Compose it validates the running PostgreSQL service; standalone execution falls back to SQLite. It never commits or prints a password.

## Runtime validation procedure

After starting the stack, validate the secure baseline with:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml ps
Invoke-RestMethod http://localhost:8080/health
Invoke-WebRequest http://localhost:8080/employee.html -UseBasicParsing
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api pytest -q /tests
docker compose --env-file .env -f infra/docker/docker-compose.yml logs --tail 100 api
```

The expected service state is `healthy` for Nginx, web, API, and PostgreSQL. The test suite covers session authentication, internal directory access, project/document authorization, audit records, public Phase 1 compatibility routes, portal availability, and health endpoints.
