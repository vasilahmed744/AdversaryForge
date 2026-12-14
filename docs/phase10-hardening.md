# Phase 10 — hardening and polish

Phase 10 is the hardening pass over Phases 6–9. No new capability was
added here; the work is fixes, enforcement review, and honest limits.

## Audit bugs fixed (from the 6 Nov 2026 audit)

1. `infra/windows/ws01/validate-workstation.ps1` checked DNS against the
   stale conceptual IP `10.10.20.10`. It now checks the runtime DC01 IP
   `192.168.210.133` from `infra/windows/config/lab-runtime.psd1`.
2. `docs/phase5-active-directory.md` referenced the non-existent
   `infra/windows/dc01/vmware-runtime.psd1`. It now references the real
   file, `infra/windows/config/lab-runtime.psd1`.

## Scope enforcement review

- Scope is checked in code at every assessment step
  (`assessment/engine.py` calls `Authorization.check_target` /
  `check_scenario` before any step action). There is no step that runs
  without a scope check, and no wildcard scope exists.
- API-001 can only be enabled by the explicit slice-config flag
  (`enable_api_001=True`); the default is disabled everywhere.
- Out-of-scope attempts are blocked, logged (`scope_violation_blocked`
  audit event), and recorded as blocked steps + blocked evidence.

## Error handling

- Engine steps catch failures per step; a failed step does not abort
  the audit trail — cleanup still runs and the job records the failure.
- Error messages are sanitized (`assessment/jobs.py:sanitize_error`):
  absolute filesystem paths are replaced with `[path]` so internal
  paths never leak into user-facing output. No tracebacks are printed
  to the caller.

## Determinism and reproducibility

- Job ids are deterministic when a seed is given (UUID v5), so the
  demo, validation, and tests reproduce the same ids.
- Test assertions never depend on wall-clock time (only on timestamp
  presence/format).

## Auditability

- Every assessment step writes an audit event, whether it succeeded,
  was blocked, was skipped, or errored. Evidence, job, and validation
  outputs are JSON files under `reports/`.

## Honest limits (do not claim otherwise)

- Live DC01 promotion / `ferrow.local` / WS01 join: NOT proven here.
- Docker `10.10.20.0/24` vs VMware `192.168.210.0/24`: unconnected.
- FastAPI stack tests require Docker + pytest on the operator machine;
  they cannot run on this VM (FastAPI/SQLAlchemy/pytest not installed).
- Wazuh is not installed or integrated; Phase 7 rules are evaluated by
  the stdlib evaluator only.
- Compose falls back to the dev default `af_dev_only_change_me` for
  `AF_POSTGRES_PASSWORD` — lab-only, never rely on it outside the
  isolated lab.

## Tests

New stdlib-unittest tests (no pytest needed):

```bash
python3 -m unittest discover -s tests -p "test_phase*.py" -v
python3 -m py_compile assessment/*.py scripts/run_assessment.py
```

Note: the pre-existing `tests/test_api.py` and `tests/test_stack.py`
still require FastAPI/SQLAlchemy/pytest and cannot even be imported on
this VM; run them with pytest inside the Docker stack instead.
