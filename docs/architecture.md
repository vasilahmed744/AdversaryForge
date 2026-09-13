# Phase 1 architecture

The current foundation represents the public edge and secure internal employee application of Ferrow Dynamics. It is a stable baseline, not an attack scenario.

```text
Browser (host:8080)
        |
        v
af-nginx (public reverse proxy)
  |                         |
  v                         v
af-web (static portal)   af-api (FastAPI)
                                |
                                v
                         af-db (PostgreSQL)
```

`af-nginx`, `af-web`, and `af-api` share the `af-dmz` Docker bridge. `af-api` and `af-db` additionally share `af-data`, an internal Docker network. PostgreSQL has no host-published port and `af-db` is inaccessible from `af-dmz`.

| Component | Responsibility | Exposure |
| --- | --- | --- |
| `af-nginx` | Public reverse proxy and access logging | Host port `8080` by default → container port `80` |
| `af-web` | Static Ferrow Dynamics corporate portal | Internal to `af-dmz` |
| `af-api` | Public company, news, department, and directory endpoints | Internal to `af-dmz` |
| `af-db` | PostgreSQL data store and Phase 1 seed persistence | Internal to `af-data` only |

Nginx adds baseline browser-security headers and forwards `/health` and `/api/` to FastAPI. It forwards all other paths to the static portal. The API emits structured JSON request events with a timestamp, source IP, method, route path, status, and duration; it deliberately omits request bodies, query strings, and headers. TLS is deliberately not represented by a self-signed or misleading configuration in Phase 1; a real certificate/mounted secret and `443` listener are a future controlled deployment decision.

The API creates/updates its relational schema at startup and seeds fictional corporate data. Phase 2 adds an idempotent in-place migration layer for the persistent Phase 1 PostgreSQL volume, server-side session records, RBAC, project/document authorization, and database audit events. The database initialization SQL records the foundation phase, while SQLAlchemy owns application tables. This keeps local startup repeatable without committing secrets or duplicating schema definitions.
