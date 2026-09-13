# Detection strategy

Phase 1 establishes local telemetry sources without claiming a deployed SIEM:

- `af-nginx` writes conventional web access logs to container stdout, including source address, timestamp, request method, path, status, and user agent.
- `af-api` emits structured JSON request events to container logs, with timestamp, source IP, method, path, response status, and duration. It excludes bodies, headers, and query strings to avoid accidental sensitive-data logging.
- PostgreSQL writes database lifecycle and connection events to container logs.

The current validation command is:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml logs --follow nginx api db web lin01
```

Wazuh collection, alert logic, false-positive handling, response procedures, and MITRE-aligned detections are Phase 7 work. They must be tested with approved lab activity only.

Phase 2 adds authentication, authorization, project-access, document-access, and logout audit events to the same structured logging path and to PostgreSQL. These events establish an application-level telemetry source for future Wazuh collection; they are not yet SIEM detections.

Phase 3 scenario events additionally carry a scenario ID in both structured JSON output and the database audit detail. This allows a future SIEM rule to distinguish approved lab scenario validation from normal application activity without logging credentials, session values, request bodies, or document contents.

Phase 4 adds `af-lin01` structured JSON events for internal request completion and engineering-catalogue access. Events include timestamp, service, host, source, resource, and result where applicable. The catalogue has no document-download endpoint, and telemetry omits document contents, credentials, tokens, and secrets. Ubuntu LIN01 deployment should additionally collect SSH, sudo, systemd, authentication, backup, and file-access telemetry; Wazuh forwarding and alert rules remain Phase 7 work.
