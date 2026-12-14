"""Phase 8 — purple-team validation harness.

Repeatable check that the Phase 6 slice and the Phase 7 detections agree:

1. Run the Phase 6 slice (API-001 explicitly enabled in the slice config).
2. Run the Phase 7 evaluator over the events the slice emitted.
3. Assert the expected detections fired; count true positives, false
   positives, and false negatives.
4. Run the same evaluator over a benign baseline (normal login +
   authorized project/document access) and assert nothing fires.
5. Attempt one out-of-scope step and assert it is blocked and logged.

Writes ``validation-report.json`` to the output directory and returns the
report dict. Deterministic job ids come from the fixed ``job_seed``.
"""

from __future__ import annotations

import json
from pathlib import Path

from assessment.detections import evaluate, load_rules
from assessment.engine import AssessmentEngine, SLICE_ASSESSMENT_ID, default_authorization
from assessment.scope import Authorization

EXPECTED_DETECTIONS = ("DET-API-001", "DET-LIN-001", "DET-LIN-002", "DET-SIEM-001")


def benign_baseline_events() -> list[dict]:
    """Normal authorized activity: login + authorized project/document access.

    linda.chen IS a Project Aurora member (see seed.py), so every access
    here is authorized and no rule should fire on it.
    """
    return [
        {
            "timestamp": "2026-11-06T00:00:00+00:00",
            "service": "adversaryforge-api",
            "event": "authentication_succeeded",
            "actor": "linda.chen",
            "result": "success",
            "source": "127.0.0.1",
        },
        {
            "timestamp": "2026-11-06T00:00:01+00:00",
            "service": "adversaryforge-api",
            "event": "project_access",
            "actor": "linda.chen",
            "resource": "project",
            "resource_id": "Project Aurora",
            "result": "success",
        },
        {
            "timestamp": "2026-11-06T00:00:02+00:00",
            "service": "adversaryforge-api",
            "event": "document_access",
            "actor": "linda.chen",
            "resource": "document",
            "resource_id": "project-aurora-overview.pdf",
            "result": "success",
        },
    ]


def run_validation(
    output_dir: Path | None = None,
    repo_root_path: Path | None = None,
    job_seed: str = "validation-2026-11-06",
    evidence_dir: Path | None = None,
) -> dict:
    """Run the full harness and write the validation report JSON."""
    root = Path(repo_root_path) if repo_root_path else Path(__file__).resolve().parents[1]
    out_dir = Path(output_dir) if output_dir else root / "reports" / "validation"
    out_dir.mkdir(parents=True, exist_ok=True)

    rules = load_rules(repo_root=root)
    engine = AssessmentEngine(
        default_authorization(), repo_root_path=root,
        output_dir=Path(evidence_dir) if evidence_dir else root / "reports" / "evidence",
        enable_api_001=True,
    )
    job, summary = engine.run_slice(job_seed=job_seed)

    slice_detections = evaluate(list(job.audit_events), rules)
    fired = sorted({d["rule_id"] for d in slice_detections})
    expected = sorted(EXPECTED_DETECTIONS)
    true_positives = sorted(set(expected) & set(fired))
    false_positives = sorted(set(fired) - set(expected))
    false_negatives = sorted(set(expected) - set(fired))

    baseline_detections = evaluate(benign_baseline_events(), rules)

    # Out-of-scope enforcement check: an authorization that does not
    # include the API target must block the BOLA step and log it.
    narrow_auth = Authorization(
        operator="assessment-operator",
        allowed_targets=("ferrow-web",),
        allowed_scenarios=("API-001",),
        expires_at=default_authorization().expires_at,
        assessment_id=f"{SLICE_ASSESSMENT_ID}-scope-check",
    )
    scope_engine = AssessmentEngine(
        narrow_auth, repo_root_path=root,
        output_dir=out_dir / "scope-check", enable_api_001=True,
    )
    scope_job, _scope_summary = scope_engine.run_slice(job_seed=f"{job_seed}-scope")
    scope_blocked = any(s["name"] == "api_bola" and s["status"] == "blocked" for s in scope_job.steps)
    scope_logged = any(
        e["event"] == "scope_violation_blocked" for e in scope_job.audit_events
    )

    report = {
        "assessment_id": SLICE_ASSESSMENT_ID,
        "job_id": job.job_id,
        "job_status": job.status,
        "slice_summary": summary,
        "expected_detections": expected,
        "fired_detections": fired,
        "true_positives": true_positives,
        "false_positives": false_positives,
        "false_negatives": false_negatives,
        "detection_count": len(slice_detections),
        "detections": slice_detections,
        "benign_baseline": {
            "events": len(benign_baseline_events()),
            "detections_fired": len(baseline_detections),
            "detections": baseline_detections,
            "passed": len(baseline_detections) == 0,
        },
        "scope_enforcement": {
            "out_of_scope_attempt_blocked": scope_blocked,
            "violation_logged": scope_logged,
            "scope_job_id": scope_job.job_id,
            "passed": bool(scope_blocked and scope_logged),
        },
        "passed": (
            not false_negatives
            and not false_positives
            and len(baseline_detections) == 0
            and scope_blocked
            and scope_logged
            and job.status == "completed"
        ),
    }
    report_path = out_dir / "validation-report.json"
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report["report_path"] = str(report_path)
    return report
