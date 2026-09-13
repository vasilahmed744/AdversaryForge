# Setup guide

## Prerequisites

- Docker Desktop running locally with Docker Compose v2
- PowerShell 7+ or Windows PowerShell
- No external network target, VPN, or corporate system is required

## Start

From the repository root:

```powershell
Copy-Item .env.example .env
docker compose --env-file .env -f infra/docker/docker-compose.yml up --build -d
docker compose --env-file .env -f infra/docker/docker-compose.yml ps
```

`AF_PUBLIC_PORT` defaults to `8080`; change it in `.env` before starting if the port is occupied. The password in `.env.example` is fictional development-only material. Do not reuse it elsewhere. The API derives its database connection from the `AF_POSTGRES_*` values; `AF_DATABASE_URL` is an optional override for advanced local development.

## Verify

```powershell
Invoke-RestMethod http://localhost:8080/health
Invoke-RestMethod http://localhost:8080/api/company
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api pytest -q /tests
```

The service list should show `af-nginx`, `af-web`, `af-api`, `af-db`, and `af-lin01` as `healthy`. The health endpoint returns exactly:

```json
{"service":"adversaryforge-api","status":"ok"}
```

LIN01 is intentionally internal-only. Verify it from the permitted API container rather than the host:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api python -c "from urllib.request import urlopen; print(urlopen('http://lin01:8081/health').read().decode())"
```

## Stop and clean up

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml down
```

The command preserves `af-postgres-data`. Removing that named volume resets local synthetic data and is intentionally not part of normal operations.
