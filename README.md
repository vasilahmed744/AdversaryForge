# AdversaryForge

Enterprise Adversary Emulation, Penetration Testing & Purple-Team Validation Lab.

AdversaryForge is designed exclusively for cybersecurity education, authorized security testing, adversary emulation, and defensive research in isolated lab environments.

Do not deploy vulnerable configurations on Internet-facing production infrastructure.

Do not test systems without explicit authorization.

## What was updated — Phases 6–10 completion (6 November 2026)

Phases 6–10 are complete as a Python-standard-library-only assessment
package. Nothing was pushed to GitHub. All 44 new tests pass on this VM
(`python3 -m unittest discover -s tests -p "test_phase*.py" -v` — 44 ran,
0 failures, verified independently). The sample report below was generated
from a real run of the pipeline (job `job-77f9c0dc0891`).

### New files

- `assessment/` (11 Python files, stdlib only) — the Phase 6–10 engine:
  - `scope.py` — authorization model (operator, allowed targets/scenarios,
    expiry) and scope-violation enforcement
  - `assets.py` — asset model from the Phase 2 seed data (Ferrow Dynamics
    portal/API, LIN01, DC01/WS01 marked planned, Aurora document
    metadata-only)
  - `paths.py` — attack-path graph (nodes, edges, prerequisites)
  - `engine.py` — orchestration of the vertical slice: web entry →
    API-001 BOLA → LIN01 catalogue → Aurora metadata check; safe,
    non-destructive, per-step audit events, cleanup step
  - `evidence.py` — JSON evidence store (timestamps, asset, finding,
    severity, proof, validation state)
  - `jobs.py` — job tracking with deterministic seeded job ids
  - `scenario_metadata.py` — reuses the Phase 3 scenario registry
  - `detections.py` — Phase 7 stdlib detection-rule evaluator
  - `validation.py` — Phase 8 purple-team harness (TP/FP/FN, benign
    baseline, scope-enforcement check)
  - `reporting.py` — Phase 9 HTML + Markdown report generator
- `detections/` — 9 JSON detection rules, one per file: API (DET-API-001,
  DET-API-002), web (DET-WEB-001, DET-WEB-002), Linux (DET-LIN-001,
  DET-LIN-002), Windows (DET-WIN-001 event 4625, DET-WIN-002 event 4104),
  SIEM (DET-SIEM-001). Each rule carries id, name, MITRE mapping, severity,
  log source, condition, and expected evidence.
- `scripts/run_assessment.py` — runs the full pipeline: Phase 6 slice →
  Phase 8 validation → Phase 9 report.
- `tests/test_phase6_engine.py`, `test_phase7_detections.py`,
  `test_phase8_validation.py`, `test_phase9_reporting.py`,
  `test_phase10_hardening.py` — 44 stdlib-unittest tests (15 + 11 + 5 + 4 + 9).
- `docs/phase6-attack-paths.md`, `docs/phase7-detection.md`,
  `docs/phase8-purple-team.md`, `docs/phase9-reporting.md`,
  `docs/phase10-hardening.md` — one guide per phase.
- `reports/AdversaryForge-Assessment-Report-2026-11-06.html` and `.md` —
  sample report from a real slice run: 1 validated high finding (BOLA,
  API-001, CWE-639, OWASP API1:2023, MITRE T1213), 4 detections fired,
  validation TP 4 / FP 0 / FN 0.
- `reports/evidence/job-77f9c0dc0891-evidence.json` and
  `job-77f9c0dc0891-job.json` — evidence and job record for that run.
- `reports/validation/validation-report.json` — purple-team validation
  result for that run.

### Changed files

- `README.md` — this section and the Phase 6–10 status below.
- `detections/README.md`, `scripts/README.md`, `attack-scenarios/README.md` —
  updated to point at the new engine, rules, and runner.
- `infra/windows/ws01/validate-workstation.ps1` — bug fix: the DNS check now
  uses the real runtime DC01 IP `192.168.210.133` instead of the stale
  conceptual `10.10.20.10`.
- `docs/phase5-active-directory.md` — bug fix: now references the real file
  `infra/windows/config/lab-runtime.psd1` instead of the non-existent
  `infra/windows/dc01/vmware-runtime.psd1`.

### What each phase does

- **Phase 6 — attack-path engine:** one authorized vertical slice (web entry
  → API-001 BOLA → LIN01 catalogue → Aurora metadata check), scope-enforced
  at every step, with evidence and job JSON. API-001 is enabled ONLY inside
  the slice config; without `--slice` the BOLA step is blocked and the
  downstream steps are skipped (secure default, verified by a live run).
- **Phase 7 — detection:** 9 JSON rules evaluated by a stdlib evaluator over
  the slice's audit events. In the slice, DET-API-001, DET-LIN-001,
  DET-LIN-002, and DET-SIEM-001 fire. The benign baseline (normal login +
  authorized access as an Aurora member) fires nothing. Windows rules are
  defined for future Windows log collection; no Windows logs are ingested
  yet, so they cannot fire here.
- **Phase 8 — purple-team validation:** the harness re-runs the slice,
  compares expected vs. fired detections, checks the benign baseline, and
  verifies an out-of-scope attempt is blocked and logged. Real result:
  passed, TP 4, FP 0, FN 0.
- **Phase 9 — reporting:** executive + technical report (scope,
  methodology, assets, validated findings with MITRE/OWASP/CWE mappings,
  business impact, remediation, retest, limits) in HTML and Markdown,
  generated from real run data.
- **Phase 10 — hardening:** the two audit bug fixes above, sanitized error
  messages (no tracebacks or absolute paths leak), deterministic seeded job
  ids, and an audit event for every step.

### How to run it

```bash
# Full pipeline: slice + validation + report (stdlib only, no Docker needed)
python3 scripts/run_assessment.py --slice

# Secure default: no --slice means API-001 stays disabled and the BOLA step is blocked
python3 scripts/run_assessment.py --seed demo-secure-default

# New Phase 6–10 tests (stdlib unittest, no pytest needed)
python3 -m unittest discover -s tests -p "test_phase*.py" -v
```

### Where the sample report lives

- `reports/AdversaryForge-Assessment-Report-2026-11-06.html` (and `.md`)
- Evidence: `reports/evidence/job-77f9c0dc0891-evidence.json`
- Validation: `reports/validation/validation-report.json`

### Honest limits

- **Live AD is NOT proven here:** DC01 promotion, live `ferrow.local`, and
  the WS01 domain join were not run on this VM — Phase 5 repo automation is
  real, but no live Windows VM/AD exists here.
- **Docker stack tests need Docker + pytest on your machine:** Docker is
  not installed on this VM, so the 5-service Compose stack was never started
  here, and Docker `10.10.20.0/24` vs VMware `192.168.210.0/24` remain
  unconnected networks.
- **Pre-existing tests cannot run on this VM:** the 30 FastAPI/pytest tests
  (`test_api.py`, `test_stack.py`, `test_ad_foundation.py`) need FastAPI,
  SQLAlchemy, and pytest, none of which are installed here and nothing was
  installed. Run them with pytest inside the Docker stack instead.
- **Wazuh is documented intent only, not integrated:** no SIEM is installed
  or running; Phase 7 rules are evaluated by the stdlib evaluator only.
- The Phase 6 engine models API behaviour from seed/scenario data; it does
  not call the live FastAPI service.
- Note: running without `--slice` overwrites the sample report with a
  blocked-run report (0 findings); re-run with `--slice` to regenerate the
  sample report above.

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

Phases 6–10 are implemented as a Python-standard-library-only assessment
package (`assessment/`) that runs without Docker, FastAPI, or pytest:

- Phase 6 attack-path engine: one authorized vertical slice (web entry →
  API-001 BOLA → LIN01 catalogue → Aurora metadata check), scope-enforced,
  evidence + job JSON under `reports/evidence/`
- Phase 7 detection rules (`detections/`, 9 JSON rules) + stdlib evaluator;
  Wazuh is **not** installed or integrated
- Phase 8 purple-team harness (`assessment/validation.py`, TP/FP/FN +
  benign baseline + scope check)
- Phase 9 report generator (HTML + Markdown sample at
  `reports/AdversaryForge-Assessment-Report-2026-11-06.html`/`.md`)
- Phase 10 hardening: audit bug fixes, error sanitization, deterministic
  seeded job ids, per-step audit events

Run the pipeline (stdlib only, synthetic lab data, safe non-destructive
checks):

```bash
python3 -m assessment.engine
python3 scripts/run_assessment.py --slice
python3 -m unittest discover -s tests -p "test_phase*.py" -v
```

Phase 6–10 guides: [attack paths](docs/phase6-attack-paths.md),
[detection](docs/phase7-detection.md), [purple team](docs/phase8-purple-team.md),
[reporting](docs/phase9-reporting.md), [hardening](docs/phase10-hardening.md).
Live DC01 promotion, Docker↔VMware networking, and the FastAPI stack
tests are **not** proven on this VM — see the Phase 10 guide.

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
assessment/              Phases 6–10 stdlib-only assessment engine, detections, validation, reporting
detections/               Phase 7 detection rules (JSON, one rule per file)
infra/docker/              Phase 1 container stack, proxy, web, API, and database init
docs/                      Architecture and engagement documentation
applications/              Reserved application ownership boundaries
infra/active-directory/    Deferred AD design artefacts only
attack-scenarios/          Phase 6 slice entry point (implementation in assessment/)
reports/                   Phase 6 evidence, Phase 8 validation, Phase 9 sample report
scripts/                   run_assessment.py (Phases 6–9 pipeline)
tests/                     Safe unit and local Compose-stack checks (Phase 6–10: stdlib unittest)
```
