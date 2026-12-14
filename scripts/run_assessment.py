#!/usr/bin/env python3
"""Run the AdversaryForge Phases 6-9 pipeline from the repository root.

    python3 scripts/run_assessment.py --slice

Runs the Phase 6 vertical slice (API-001 enabled ONLY inside the slice
config), the Phase 8 purple-team validation, and generates the Phase 9
report (HTML + Markdown) under reports/. Without ``--slice``, API-001
stays disabled and the BOLA step is blocked — the secure default.

Safe, non-destructive, synthetic lab data only. No live systems are
contacted; no Wazuh/SIEM, Docker, or FastAPI is required.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from assessment.detections import evaluate, load_rules  # noqa: E402
from assessment.engine import AssessmentEngine, default_authorization  # noqa: E402
from assessment.reporting import REPORT_BASENAME, build_report_data, write_report  # noqa: E402
from assessment.validation import run_validation  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the AdversaryForge assessment slice.")
    parser.add_argument("--slice", action="store_true",
                        help="Enable API-001 inside the slice config only (default: disabled).")
    parser.add_argument("--seed", default="demo-2026-11-06",
                        help="Deterministic job seed (default: demo-2026-11-06).")
    parser.add_argument("--output-dir", default=None,
                        help="Report output directory (default: <repo>/reports).")
    args = parser.parse_args(argv)

    reports_dir = Path(args.output_dir) if args.output_dir else REPO_ROOT / "reports"
    evidence_dir = REPO_ROOT / "reports" / "evidence"

    engine = AssessmentEngine(
        default_authorization(), repo_root_path=REPO_ROOT,
        output_dir=evidence_dir, enable_api_001=args.slice,
    )
    job, summary = engine.run_slice(job_seed=args.seed)
    print("== Phase 6 slice ==")
    print(json.dumps(summary, indent=2, sort_keys=True))

    validation = run_validation(
        output_dir=REPO_ROOT / "reports" / "validation",
        repo_root_path=REPO_ROOT, job_seed=args.seed,
    )
    print("== Phase 8 validation ==")
    print(json.dumps(
        {k: validation[k] for k in
         ("job_id", "job_status", "true_positives", "false_positives",
          "false_negatives", "passed")},
        indent=2, sort_keys=True))

    rules = load_rules(repo_root=REPO_ROOT)
    detections = evaluate(list(job.audit_events), rules)
    evidence_records = []
    evidence_path = Path(summary["evidence_path"]) if summary.get("evidence_path") else None
    if evidence_path and evidence_path.is_file():
        evidence_records = json.loads(evidence_path.read_text(encoding="utf-8"))["records"]

    report_data = build_report_data(job, evidence_records, detections, validation)
    md_path, html_path = write_report(report_data, reports_dir, REPORT_BASENAME)
    print("== Phase 9 report ==")
    print(f"Markdown: {md_path}")
    print(f"HTML: {html_path}")
    print(f"Validation report: {validation['report_path']}")
    return 0 if job.status == "completed" and validation["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
