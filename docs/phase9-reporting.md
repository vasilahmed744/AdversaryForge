# Phase 9 — professional reporting

Phase 9 adds a stdlib-only report generator (`assessment/reporting.py`)
that builds an executive + technical report from real run data — never
a hand-written sample.

## Contents

- Executive summary, scope, and methodology
- Assets (including `planned` DC01/WS01, marked not assessed)
- The attack path actually executed
- Validated findings with severity, business impact, evidence,
  MITRE/OWASP/CWE mappings (reused from the Phase 3 scenario registry),
  and remediation
- Detections fired, purple-team validation results (TP/FP/FN)
- Retest guidance and honest limits

## Generate it

```bash
python3 scripts/run_assessment.py --slice
```

This writes the sample report generated from a real slice run:

- `reports/AdversaryForge-Assessment-Report-2026-11-06.html`
- `reports/AdversaryForge-Assessment-Report-2026-11-06.md`

Both files are produced by the generator from the same run data
(evidence JSON + detections + validation report). If you re-run the
pipeline, the reports are regenerated from the new run.

## Limits

- Reports describe the lab slice only. They are not a claim about the
  live Docker stack, live AD, or any production system.
- Severity and business impact are lab-calibrated (synthetic data, no
  real business exposure); re-calibrate before using the format for a
  real engagement.
