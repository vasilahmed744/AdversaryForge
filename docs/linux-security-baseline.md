# LIN01 Linux security baseline

LIN01 is the Ferrow Dynamics internal engineering host, intended for Ubuntu Server 22.04/24.04 at `10.10.20.30`. Phase 4 uses `af-lin01` as a reproducible container model and does not present it as a replacement for a managed VM.

## Identity and permissions

| Identity | Type | Purpose | Privilege model |
| --- | --- | --- | --- |
| `ferrowapp` | System service account | Owns the engineering catalogue and document directory | Non-login, non-root; member of `ferrow-engineering` |
| `backupsvc` | System service account | Reserved for future controlled backup operation | Non-login, no sudo, no current document write permission |
| `monitoring` | System service account | Owns protected Ferrow service logs | Non-login, no sudo |
| `ferrow-engineering` | System group | Access boundary for approved engineering service assets | No administrative authority |

The guarded Ubuntu baseline scripts create no passwords, keys, sudoers entries, remote connections, cron jobs, or package installations. `setup.sh` requires root, an Ubuntu host whose short hostname is exactly `LIN01`, and `AF_LAB_TARGET=LIN01`; otherwise it exits before changing the system.

| Path | Owner:group | Mode | Purpose |
| --- | --- | --- | --- |
| `/opt/ferrow` and child service/script paths | `root:ferrow-engineering` | `0750` | Reviewed application and administration material |
| `/srv/ferrow/documents` | `ferrowapp:ferrow-engineering` | `0750` | Restricted synthetic engineering assets |
| `Project_Aurora_Prototype.pdf` | `ferrowapp:ferrow-engineering` | `0640` | Synthetic business objective; no real data |
| `/var/log/ferrow` | `monitoring:ferrow-engineering` | `0750` | Protected local service telemetry |
| `/etc/ferrow` | `root:ferrow-engineering` | `0750` | Reserved secure configuration directory |

## Service and exposure baseline

- The catalogue container runs as UID/GID `10001` (`ferrowapp`), never as root.
- LIN01 exposes TCP `8081` only on `AF-INTERNAL`; it has no published host port, SSH listener, public Nginx path, or interactive admin interface in Compose.
- The service disables OpenAPI and interactive documentation routes and returns only synthetic catalogue metadata. It never serves the document file.
- The systemd unit template applies `NoNewPrivileges`, protected system/home paths, a private temporary directory, and a minimal write path for logs.
- Secrets must be injected at deployment through an approved local secret mechanism, never stored in Git, JavaScript, log events, or this baseline.

## Telemetry

`af-lin01` emits JSON records with a timestamp, service, host, source, request metadata, and catalogue-access outcome. It deliberately excludes request bodies, credentials, tokens, document contents, and secrets. A full Ubuntu deployment should additionally collect authentication, SSH, sudo, systemd journal, file-access/auditd, backup, and application records for future SIEM01 ingestion.

## Future controlled scenarios

`LINUX-001` (unsafe sudo), `LINUX-002` (backup permissions), `LINUX-003` (writable service configuration), and `LINUX-004` (scheduled task) are design placeholders only. Future implementation must add each to a centralized registry, default it to `false`, bound it to the dedicated lab host, produce auditable telemetry, and restore the baseline when disabled. No Linux weakness is active in Phase 4.
