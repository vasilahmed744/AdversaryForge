# AdversaryForge

Enterprise Adversary Emulation, Penetration Testing & Purple-Team Validation Lab.

AdversaryForge is designed exclusively for cybersecurity education, authorized security testing, adversary emulation, and defensive research in isolated lab environments.

Do not deploy vulnerable configurations on Internet-facing production infrastructure.

Do not test systems without explicit authorization.

## Current status

This repository implements a stable Phase 1 foundation, a secure **Phase 2 enterprise application**, an explicit, disabled-by-default **Phase 3 scenario framework**, Phase 4 Linux/network segmentation, and a Phase 5 Active Directory deployment foundation:

- A professional responsive corporate website behind Nginx
- A FastAPI public API and required `/health` contract
- PostgreSQL, a persistent named volume, and idempotent synthetic seed data
- Segmented Docker networks for DMZ, internal engineering, and database isolation
- Container health checks and safe pytest coverage
- Architecture, network, threat-model, setup, and operational documentation
- Argon2 authentication, opaque server-side sessions, RBAC, projects, documents, and audit logging
- Lab-only scenario registry with controlled Web/API validation paths; all flags default to secure mode
- Internal-only LIN01 engineering catalogue, non-root container runtime, protected synthetic business asset, and guarded Ubuntu baseline scripts
- Guarded DC01/WS01 PowerShell deployment, synthetic AD object inputs, DNS/GPO/telemetry plans, and no enabled AD weakness

Active Directory, controlled vulnerabilities, attack-path execution, SIEM integration, and reporting scenarios are intentionally deferred to later phases.

## Quick start

Prerequisites: Docker Desktop with Docker Compose v2. No external systems are contacted.

```powershell
Copy-Item .env.example .env
docker compose --env-file .env -f infra/docker/docker-compose.yml up --build -d
docker compose --env-file .env -f infra/docker/docker-compose.yml ps
```

Open `http://localhost:8080`, then verify the API:

```powershell
Invoke-RestMethod http://localhost:8080/health
Invoke-RestMethod http://localhost:8080/api/company
```

Expected health response:

```json
{"service":"adversaryforge-api","status":"ok"}
```

## Operations

Stop the platform while preserving its seeded PostgreSQL volume:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml down
```

View service logs:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml logs --follow nginx api db web
```

Run the complete safe test suite against the running Compose stack:

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml exec api pytest -q /tests
```

Run only API/unit tests (without the reverse-proxy checks):

```powershell
docker compose --env-file .env -f infra/docker/docker-compose.yml exec -e AF_RUN_STACK_TESTS=false api pytest -q /tests/test_api.py
```

More detail is in [the setup guide](docs/setup-guide.md), [architecture](docs/architecture.md), and [troubleshooting guide](docs/troubleshooting.md).

Phase 2 authentication, RBAC, API, employee-portal, and audit details are in [the enterprise application guide](docs/phase2-enterprise-application.md).

Phase 3 scenario controls, mappings, telemetry, and validation workflow are in [the security scenario guide](docs/phase3-security-scenarios.md).

Phase 4 network boundaries, LIN01 deployment model, and Linux secure baseline are in [the Linux infrastructure guide](docs/phase4-linux-infrastructure.md), [network design](docs/network-design.md), and [network access policy](docs/network-access-policy.md).

Phase 5 Active Directory design and Windows VM deployment boundaries are in [the AD foundation guide](docs/phase5-active-directory.md) and [identity architecture](docs/identity-architecture.md).

For the current VMware Host-only DC01/WS01 operator commands, use [Windows lab quickstart](docs/windows-lab-quickstart.md).

## Safety and scope

All people, systems, assets, documents, and values in this project are fictional. Phase 1 exposes PostgreSQL to no host port and contains no authentication bypasses, secrets exposure, footholds, or offensive tooling. Future exercise scenarios must remain individually feature-gated, validate their isolated lab boundary, and default to secure behaviour.

## Repository map

```text
infra/docker/              Phase 1 container stack, proxy, web, API, and database init
docs/                      Architecture and engagement documentation
applications/              Reserved application ownership boundaries
infra/active-directory/    Deferred AD design artefacts only
detections/                Reserved for later detection engineering
attack-scenarios/          Reserved for approved, gated future scenarios
reports/                   Reserved for Phase 9 reporting material
tests/                     Safe unit and local Compose-stack checks
```
