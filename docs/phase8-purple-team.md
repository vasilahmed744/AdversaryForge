# Phase 8 — purple-team validation

Phase 8 adds a repeatable harness (`assessment/validation.py`) that
checks the Phase 6 slice and the Phase 7 detections agree with each other.

## What the harness does

1. Runs the Phase 6 slice (API-001 explicitly enabled in the slice config).
2. Runs the Phase 7 evaluator over the events the slice emitted.
3. Asserts the expected detections fired and counts true positives,
   false positives, and false negatives.
   Expected in the slice: DET-API-001, DET-LIN-001, DET-LIN-002, DET-SIEM-001.
4. Runs the evaluator over a benign baseline (normal login + authorized
   project/document access as Aurora member linda.chen) and asserts
   nothing fires.
5. Attempts one out-of-scope step (an authorization without the `ferrow-api`
   target) and asserts it is blocked **and** logged.

## Run it

```bash
python3 scripts/run_assessment.py --slice   # runs validation as part of the pipeline
python3 -m unittest discover -s tests -p "test_phase8*" -v
```

The harness writes `reports/validation/validation-report.json` and
returns a report dict with a top-level `passed` boolean. `passed` is
true only when there are no false positives, no false negatives, the
benign baseline fires nothing, the scope check is blocked and logged,
and the slice job completed.

## Limits

- The harness validates the stdlib engine and evaluator only. It does
  not validate the live FastAPI stack, Docker services, or a real SIEM.
- Detection quality is only as good as the emitted events: a step that
  fails to log an event cannot be detected, which is why every engine
  step writes an audit event by construction.
