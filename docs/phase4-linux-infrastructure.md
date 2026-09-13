# Phase 4 — Linux infrastructure and segmentation

Phase 4 evolves AdversaryForge into a segmented, local enterprise integration model without deploying Windows, Active Directory, SIEM, or an attack path.

## Components

- **DMZ01:** logical Ubuntu public application host represented by `af-nginx`, `af-web`, and `af-api` on `AF-DMZ`.
- **LIN01:** intended Ubuntu internal engineering host represented by `af-lin01` on `AF-INTERNAL` at `10.10.20.30`.
- **Engineering catalogue:** `engineering-internal.ferrow.local` conceptual service name, listening on TCP `8081` only inside `AF-INTERNAL`. It provides health and synthetic project/document catalogue metadata.
- **Business asset:** `Project_Aurora_Prototype.pdf` is a minimal synthetic training PDF in LIN01's protected document directory. It contains no real confidential material and has no HTTP download route.

## Runtime model and deployment boundary

`docker compose` is the integration model. It validates service startup, internal DNS reachability, network membership, non-public exposure, and structured logs. The Ubuntu host baseline under `infra/linux/lin01` is a deliberately guarded preparation scaffold: it creates only local service accounts and secure folders on a dedicated host named `LIN01`. VM images and machine-specific configuration are intentionally not committed.

## Start and validate

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml config --quiet
docker compose --env-file .env -f infra/docker/docker-compose.yml up --build -d
docker compose --env-file .env -f infra/docker/docker-compose.yml ps
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api pytest -q /tests
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api python -c "from urllib.request import urlopen; print(urlopen('http://lin01:8081/v1/catalogue').read().decode())"
docker compose --env-file .env -f infra/docker/docker-compose.yml logs --tail=100 lin01
```

The Compose health list should contain `af-nginx`, `af-web`, `af-api`, `af-db`, and `af-lin01`, all `healthy`. The internal catalogue command runs from the permitted dual-homed API connector. It is not a host command and does not make LIN01 public.

## Negative segmentation checks

```powershell
Invoke-WebRequest http://localhost:8080/engineering-internal/health
docker compose --env-file .env -f infra/docker/docker-compose.yml port lin01 8081
docker compose --env-file .env -f infra/docker/docker-compose.yml port db 5432
```

The first command should return HTTP `404`; the latter two commands should report no published port. Those outcomes confirm the internal service and database are not accidentally available from the host/public edge.

## Troubleshooting

If LIN01 fails its health check, inspect only local lab logs:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml logs lin01
```

Network subnets are explicitly configured. A pre-existing Docker network with an incompatible configuration may require `docker compose ... down` followed by `up --build -d`; this preserves the named PostgreSQL volume. Do not remove volumes unless intentionally resetting synthetic local data.
