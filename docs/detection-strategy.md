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

Phase 5 defines Windows/AD collection prerequisites but does not deploy a collector. Priority sources are Security successful/failed logons (4624/4625), explicit credential use (4648), privileged logon (4672), process creation (4688), account creation/change (4720/4722/4724), group changes (4728/4732/4756), account lockout (4740), Kerberos ticket activity (4768/4769/4771), service installation (7045), scheduled-task changes (4698/4702), PowerShell module/script-block events (4103/4104), Defender, Firewall, DNS, and AD DS logs. Script-block/transcription retention must be protected because scripts may handle sensitive operational material; no passwords or credentials should be placed in custom telemetry.
