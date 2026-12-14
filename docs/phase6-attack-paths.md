# Phase 6 — integrated attack-path engine

Phase 6 adds a stdlib-only assessment engine in `assessment/` at the
repository root. It runs one authorized assessment job end-to-end over a
single vertical slice; it is not an exploit framework and contains no
offensive tooling.

## The slice

```text
external/web entry -> API-001 BOLA (document metadata only)
                   -> LIN01 catalogue (metadata only)
                   -> Project Aurora prototype metadata check (read-only)
```

- **Scope first.** Every step checks its target (and scenario, where
  relevant) against an explicit, time-limited `Authorization`
  (`assessment/scope.py`). Out-of-scope steps are blocked and logged,
  never executed. DC01/WS01 are `planned` assets and are never valid
  slice targets.
- **API-001 is disabled by default.** It is enabled only when the slice
  config explicitly passes `enable_api_001=True`
  (`scripts/run_assessment.py --slice`). There is no other toggle.
- **Safe checks only.** Metadata reads only. No writes to lab systems,
  no downloads, no exfiltration, synthetic data only. The Aurora
  prototype is checked by file size + PDF header bytes only
  (`download_available` is false).
- **Evidence + audit.** Every step writes an audit event (success or
  blocked) and evidence records (`assessment/evidence.py`, JSON per job
  under `reports/evidence/`). Job tracking (id, status, steps, errors)
  is in `assessment/jobs.py`; job ids are deterministic when a seed is
  given, so test runs are reproducible.

## Run it

From the repository root (Python 3.12, stdlib only — no Docker,
FastAPI, or pytest needed):

```bash
python3 -m assessment.engine            # demo slice, API-001 enabled
python3 scripts/run_assessment.py --slice   # slice + validation + report
python3 scripts/run_assessment.py           # secure default: BOLA step blocked
```

## Limits

- The engine models the API behaviour from the Phase 2/3 seed data and
  scenario registry; it does not call the live FastAPI service. The
  FastAPI stack tests still require Docker + pytest on the operator
  machine.
- Live DC01 promotion / `ferrow.local` / WS01 join are NOT proven here.
- Docker `10.10.20.0/24` and VMware `192.168.210.0/24` remain unconnected.
