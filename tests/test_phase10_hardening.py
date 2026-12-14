"""Phase 10 hardening tests — stdlib unittest only.

Covers the two audit bug fixes, error sanitization, determinism, and
auditability of the new code.
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from assessment.engine import AssessmentEngine, default_authorization  # noqa: E402
from assessment.jobs import sanitize_error  # noqa: E402


class TestAuditBugFixes(unittest.TestCase):
    def test_ws01_validator_uses_runtime_dc01_ip(self):
        ps1 = (REPO_ROOT / "infra/windows/ws01/validate-workstation.ps1").read_text(encoding="utf-8")
        self.assertIn("192.168.210.133", ps1)
        self.assertNotIn("10.10.20.10", ps1)

    def test_phase5_doc_references_real_runtime_file(self):
        doc = (REPO_ROOT / "docs/phase5-active-directory.md").read_text(encoding="utf-8")
        self.assertIn("infra/windows/config/lab-runtime.psd1", doc)
        self.assertNotIn("infra/windows/dc01/vmware-runtime.psd1", doc)
        self.assertTrue((REPO_ROOT / "infra/windows/config/lab-runtime.psd1").is_file())

    def test_runtime_file_contains_the_fixed_ip(self):
        psd1 = (REPO_ROOT / "infra/windows/config/lab-runtime.psd1").read_text(encoding="utf-8")
        self.assertIn("192.168.210.133", psd1)


class TestErrorHandling(unittest.TestCase):
    def test_sanitize_error_removes_absolute_paths(self):
        message = sanitize_error(f"failed to open {REPO_ROOT}/infra/docker/api/app/main.py")
        self.assertNotIn(str(REPO_ROOT), message)
        self.assertNotIn("main.py", message)
        self.assertIn("[path]", message)

    def test_engine_error_does_not_leak_traceback_or_paths(self):
        # Force an unexpected error inside a step by pointing the engine
        # at a repo root without the Aurora asset; the job must record a
        # sanitized error, not raise.
        with tempfile.TemporaryDirectory() as tmp:
            empty_root = Path(tmp) / "empty-repo"
            empty_root.mkdir()
            engine = AssessmentEngine(default_authorization(), repo_root_path=empty_root,
                                      output_dir=Path(tmp) / "out", enable_api_001=True)
            job, summary = engine.run_slice(job_seed="test-error-1")
        for error in job.errors:
            self.assertNotIn(str(REPO_ROOT), error)
            self.assertNotIn("Traceback", error)
        # The Aurora step records "not_found" evidence instead of crashing.
        self.assertIn(job.status, ("completed", "blocked", "failed"))

    def test_bad_output_dir_is_recorded_not_raised(self):
        # An unwritable output dir must not crash the run with a traceback.
        engine = AssessmentEngine(default_authorization(), repo_root_path=REPO_ROOT,
                                  output_dir=Path("/proc/definitely-not-writable-af"),
                                  enable_api_001=True)
        job, _summary = engine.run_slice(job_seed="test-error-2")
        self.assertTrue(job.errors)
        self.assertNotIn("Traceback", " ".join(job.errors))


class TestDeterminismAndAuditability(unittest.TestCase):
    def test_same_seed_same_job_id_and_same_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            e1 = AssessmentEngine(default_authorization(), repo_root_path=REPO_ROOT,
                                  output_dir=out, enable_api_001=True)
            job1, sum1 = e1.run_slice(job_seed="test-determinism")
            e2 = AssessmentEngine(default_authorization(), repo_root_path=REPO_ROOT,
                                  output_dir=out, enable_api_001=True)
            job2, sum2 = e2.run_slice(job_seed="test-determinism")
        self.assertEqual(job1.job_id, job2.job_id)
        self.assertEqual(sum1["findings"], sum2["findings"])
        self.assertEqual(sum1["evidence_records"], sum2["evidence_records"])

    def test_every_step_has_an_audit_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            engine = AssessmentEngine(default_authorization(), repo_root_path=REPO_ROOT,
                                      output_dir=Path(tmp), enable_api_001=True)
            job, _summary = engine.run_slice(job_seed="test-audit-1")
        step_names = {s["name"] for s in job.steps}
        self.assertIn("cleanup", step_names)
        # One audit event per step at minimum, plus the cleanup event.
        self.assertGreaterEqual(len(job.audit_events), len(job.steps))
        for event in job.audit_events:
            self.assertIn("timestamp", event)
            self.assertIn("service", event)
            self.assertIn("event", event)
            # Timestamps are ISO-8601 shaped; exact wall-clock value is
            # never asserted.
            self.assertRegex(event["timestamp"], r"^\d{4}-\d{2}-\d{2}T")

    def test_no_real_credentials_in_new_code(self):
        # The new package must not contain credential values or secret-like
        # assignments; the only "password" mentions allowed are none.
        for path in (REPO_ROOT / "assessment").rglob("*.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, re.compile(r"(?i)(password|api_key|secret)\s*=\s*['\"][^'\"]+['\"]"))


if __name__ == "__main__":
    unittest.main()
