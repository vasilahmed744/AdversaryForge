"""Phase 9 reporting tests — stdlib unittest only.

Reports are generated from a REAL slice run, never from hand-written
fixtures, so these tests exercise the generator end to end.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from assessment.detections import evaluate, load_rules  # noqa: E402
from assessment.engine import AssessmentEngine, default_authorization  # noqa: E402
from assessment.reporting import build_report_data, render_html, render_markdown, write_report  # noqa: E402
from assessment.validation import run_validation  # noqa: E402


def real_run(tmp: Path):
    """Run a real slice + validation in a temp dir; return report data."""
    engine = AssessmentEngine(default_authorization(), repo_root_path=REPO_ROOT,
                              output_dir=tmp / "evidence", enable_api_001=True)
    job, summary = engine.run_slice(job_seed="test-report-1")
    rules = load_rules(repo_root=REPO_ROOT)
    detections = evaluate(list(job.audit_events), rules)
    validation = run_validation(output_dir=tmp / "validation", repo_root_path=REPO_ROOT,
                                job_seed="test-report-1", evidence_dir=tmp / "evidence-val")
    evidence_path = Path(summary["evidence_path"])
    records = json.loads(evidence_path.read_text(encoding="utf-8"))["records"]
    data = build_report_data(job, records, detections, validation)
    return data, job, records, detections, validation


class TestReporting(unittest.TestCase):
    def test_report_generated_from_real_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, job, _records, _dets, _val = real_run(Path(tmp))
        self.assertEqual(data["job_id"], job.job_id)
        self.assertEqual(data["job_status"], "completed")
        self.assertEqual(len(data["findings"]), 1)
        finding = data["findings"][0]
        self.assertEqual(finding["severity"], "high")
        self.assertIn("CWE-639", finding["cwe"])
        self.assertIn("API1:2023", finding["owasp"])
        self.assertIn("T1213", finding["mitre"])
        self.assertIn("remediation", finding)  # remediation present
        self.assertTrue(finding["remediation"])
        self.assertTrue(finding["business_impact"])
        self.assertEqual(len(data["detections"]), 4)
        self.assertTrue(data["validation"]["passed"])

    def test_markdown_contains_required_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, _job, _r, _d, _v = real_run(Path(tmp))
        md = render_markdown(data)
        for section in ("## Executive summary", "## Scope", "## Methodology",
                        "## Assets", "## Attack path", "## Validated findings",
                        "## Detections fired", "## Purple-team validation",
                        "## Retest", "## Limits"):
            self.assertIn(section, md)
        self.assertIn("CWE-639", md)
        self.assertIn("T1213", md)
        self.assertIn("DET-API-001", md)

    def test_html_escapes_content_and_contains_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, _job, _r, _d, _v = real_run(Path(tmp))
        html_doc = render_html(data)
        self.assertIn("<!DOCTYPE html>", html_doc)
        self.assertIn("CWE-639", html_doc)
        self.assertIn("DET-SIEM-001", html_doc)
        self.assertNotIn("<script>", html_doc)

    def test_write_report_writes_both_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            data, _job, _r, _d, _v = real_run(Path(tmp))
            md_path, html_path = write_report(data, Path(tmp), "Test-Report")
            self.assertTrue(md_path.is_file())
            self.assertTrue(html_path.is_file())
            self.assertGreater(md_path.stat().st_size, 1000)
            self.assertGreater(html_path.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
