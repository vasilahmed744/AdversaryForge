# Scripts

`run_assessment.py` runs the Phases 6–9 pipeline (assessment slice,
purple-team validation, report generation) with the Python standard
library only:

```bash
python3 scripts/run_assessment.py --slice   # slice + validation + report
python3 scripts/run_assessment.py           # secure default: BOLA step blocked
```

Safe, non-destructive, synthetic lab data only. No Docker, FastAPI, or
SIEM is required. See [the Phase 6 guide](../docs/phase6-attack-paths.md).

A future reset script must validate that it affects only the
AdversaryForge lab before taking action.
