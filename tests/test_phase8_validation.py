"""Phase 8 purple-team validation tests — stdlib unittest only."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from assessment.validation import EXPECTED_DETECTIONS, benign_baseline_events, run_validation  # noqa: E402
from assessment.detections import evaluate, load_rules  # noqa: E402
from assessment.engine import AssessmentEngine, default_authorization  # noqa: E402
from assessment.scope import Authorization  # noqa: E402


class TestValidationHarness(unittest.TestCase):
    def test_full_harness_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_validation(output_dir=Path(tmp), repo_root_path=REPO_ROOT,
                                    job_seed="test-validation-1", evidence_dir=Path(tmp) / "evidence")
        self.assertTrue(report["passed"])
        self.assertEqual(report["false_positives"], [])
        self.assertEqual(report["false_negatives"], [])
        self.assertEqual(report["true_positives"], sorted(EXPECTED_DETECTIONS))
        self.assertEqual(report["job_status"], "completed")

    def test_validation_report_json_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_validation(output_dir=Path(tmp), repo_root_path=REPO_ROOT,
                                    job_seed="test-validation-2", evidence_dir=Path(tmp) / "evidence")
            report_path = Path(report["report_path"])
            self.assertTrue(report_path.is_file())
            stored = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(stored["passed"])
            self.assertEqual(stored["job_id"], report["job_id"])

    def test_benign_baseline_produces_no_detection(self):
        rules = load_rules(repo_root=REPO_ROOT)
        detections = evaluate(benign_baseline_events(), rules)
        self.assertEqual(detections, [])
        with tempfile.TemporaryDirectory() as tmp:
            report = run_validation(output_dir=Path(tmp), repo_root_path=REPO_ROOT,
                                    job_seed="test-validation-3", evidence_dir=Path(tmp) / "evidence")
        self.assertTrue(report["benign_baseline"]["passed"])
        self.assertEqual(report["benign_baseline"]["detections_fired"], 0)

    def test_expected_detection_missing_is_a_false_negative(self):
        # Simulate a broken rule set (drop DET-API-001) and confirm the
        # harness accounting catches the gap instead of silently passing.
        rules = [r for r in load_rules(repo_root=REPO_ROOT) if r["id"] != "DET-API-001"]
        events = [
            {"event": "scenario_access_granted", "actor": "sarah.miller",
             "result": "simulated", "scenario_id": "API-001"},
        ]
        fired = {d["rule_id"] for d in evaluate(events, rules)}
        missing = sorted(set(EXPECTED_DETECTIONS) - fired)
        self.assertIn("DET-API-001", missing)

    def test_out_of_scope_attempt_is_blocked_and_logged(self):
        with tempfile.TemporaryDirectory() as tmp:
            narrow = Authorization(
                operator="assessment-operator",
                allowed_targets=("ferrow-web",),
                allowed_scenarios=("API-001",),
                expires_at=default_authorization().expires_at,
                assessment_id="test-scope-check",
            )
            engine = AssessmentEngine(narrow, repo_root_path=REPO_ROOT,
                                      output_dir=Path(tmp), enable_api_001=True)
            job, _summary = engine.run_slice(job_seed="test-scope-1")
        self.assertEqual(job.status, "blocked")
        bola = [s for s in job.steps if s["name"] == "api_bola"]
        self.assertEqual(len(bola), 1)
        self.assertEqual(bola[0]["status"], "blocked")
        self.assertTrue(any(e["event"] == "scope_violation_blocked"
                            for e in job.audit_events))


if __name__ == "__main__":
    unittest.main()
