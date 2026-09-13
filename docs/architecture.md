# Phase 4 architecture

The current foundation represents the public edge, secure employee application, and the first internal Linux service of Ferrow Dynamics. It remains a secure baseline, not an attack scenario.

```text
Authorized host (host:8080)
        |
        v
af-nginx / DMZ01 (public reverse proxy)
  |                         |
  v                         v
af-web (static portal)   af-api (FastAPI application connector)
                                |                 |
                                v                 v
                         af-db (PostgreSQL)   af-lin01 / LIN01
                                               internal catalogue
```

`af-nginx`, `af-web`, and `af-api` share `AF-DMZ` (`10.10.10.0/24`). `af-api` is the sole service also attached to `AF-INTERNAL` (`10.10.20.0/24`) to support the engineering catalogue at LIN01 (`10.10.20.30`). `af-api` and `af-db` additionally share `AF-DATA` (`10.10.30.0/24`). PostgreSQL and LIN01 have no host-published ports.

| Component | Responsibility | Exposure |
| --- | --- | --- |
| `af-nginx` | Public reverse proxy and access logging | Host port `8080` by default → container port `80` |
| `af-web` | Static Ferrow Dynamics corporate portal | Internal to `af-dmz` |
| `af-api` | Public company, news, department, and directory endpoints | Internal to `af-dmz` |
| `af-db` | PostgreSQL data store and Phase 1 seed persistence | Internal to `af-data` only |
| `af-lin01` | Internal engineering catalogue and protected synthetic asset | Internal to `af-internal` only |

Nginx adds baseline browser-security headers and forwards `/health` and `/api/` to FastAPI. It forwards all other paths to the static portal. The API emits structured JSON request events with a timestamp, source IP, method, route path, status, and duration; it deliberately omits request bodies, query strings, and headers. TLS is deliberately not represented by a self-signed or misleading configuration in Phase 1; a real certificate/mounted secret and `443` listener are a future controlled deployment decision.

The API creates/updates its relational schema at startup and seeds fictional corporate data. Phase 2 adds an idempotent in-place migration layer for the persistent Phase 1 PostgreSQL volume, server-side session records, RBAC, project/document authorization, and database audit events. Phase 4's LIN01 service has no database dependency and logs safe JSON request/catalogue events for later SIEM ingestion. The database initialization SQL records the foundation phase, while SQLAlchemy owns application tables. This keeps local startup repeatable without committing secrets or duplicating schema definitions.
