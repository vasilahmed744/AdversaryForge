# Troubleshooting

## A container is not healthy

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml ps
docker compose --env-file .env -f infra/docker/docker-compose.yml logs nginx api db web lin01
```

`af-api` waits for PostgreSQL health before it starts. If PostgreSQL remains unhealthy, first inspect its logs and verify the `AF_POSTGRES_DB`, `AF_POSTGRES_USER`, and `AF_POSTGRES_PASSWORD` values in `.env` are consistent. `AF_DATABASE_URL` is an optional advanced override only.

`af-lin01` has no host port by design. Use `docker compose ... exec api` to test its internal health endpoint; trying it from `localhost` is expected to fail.

## Port 8080 is already in use

Choose an unused local port in `.env`, for example `AF_PUBLIC_PORT=8081`, then recreate the stack:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml down
docker compose --env-file .env -f infra/docker/docker-compose.yml up --build -d
```

## Database settings were changed after first startup

PostgreSQL initialization variables apply when its volume is first created. Restore the previous values, or intentionally remove only the known `af-postgres-data` volume after confirming it contains no material you need. This is a local lab recovery action, not a routine start command.

## Tests cannot reach Nginx

Run the full suite only after `docker compose ... ps` reports the Nginx service healthy. The stack test uses the internal Compose service name `nginx`; it never calls an external system.
