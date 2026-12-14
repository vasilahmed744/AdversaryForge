"""Phase 6 engine tests — stdlib unittest only (no pytest/FastAPI needed)."""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from assessment import assets  # noqa: E402
from assessment.engine import AssessmentEngine, default_authorization  # noqa: E402
from assessment.jobs import deterministic_job_id  # noqa: E402
from assessment.scope import Authorization, ScopeViolation, authorize_from_config  # noqa: E402


def _auth(**overrides):
    base = {
        "operator": "assessment-operator",
        "allowed_targets": ("ferrow-web", "ferrow-api", "lin01"),
        "allowed_scenarios": ("API-001",),
        "expires_at": datetime.now(timezone.utc) + timedelta(hours=24),
        "assessment_id": "test-slice",
    }
    base.update(overrides)
    return Authorization(**base)


class TestScope(unittest.TestCase):
    def test_out_of_scope_target_raises(self):
        auth = _auth(allowed_targets=("ferrow-web",))
        with self.assertRaises(ScopeViolation):
            auth.check_target("dc01")

    def test_out_of_scope_scenario_raises(self):
        auth = _auth(allowed_scenarios=())
        with self.assertRaises(ScopeViolation):
            auth.check_scenario("API-001")

    def test_expired_authorization_blocks_everything(self):
        auth = _auth(expires_at=datetime.now(timezone.utc) - timedelta(minutes=1))
        self.assertTrue(auth.is_expired())
        with self.assertRaises(ScopeViolation):
            auth.check_target("ferrow-web")

    def test_empty_scope_authorizes_nothing(self):
        auth = _auth(allowed_targets=(), allowed_scenarios=())
        with self.assertRaises(ScopeViolation):
            auth.check_target("ferrow-web")

    def test_authorize_from_config_defaults_to_empty_scope(self):
        auth = authorize_from_config({"operator": "op"})
        self.assertEqual(auth.allowed_targets, ())
        self.assertEqual(auth.allowed_scenarios, ())

    def test_authorize_from_config_rejects_bad_expiry(self):
        with self.assertRaises(ValueError):
            authorize_from_config({"expires_at": "not-a-date"})


class TestAssets(unittest.TestCase):
    def test_load_assets_marks_dc01_and_ws01_planned(self):
        by_id = {a.asset_id: a for a in assets.load_assets()}
        self.assertEqual(by_id["dc01"].status, "planned")
        self.assertEqual(by_id["ws01"].status, "planned")
        self.assertEqual(by_id["lin01"].status, "active")

    def test_slice_actor_is_not_an_aurora_member(self):
        self.assertFalse(assets.can_access_document("sarah.miller", "project-aurora-overview.pdf"))
        self.assertTrue(assets.can_access_document("linda.chen", "project-aurora-overview.pdf"))
        self.assertTrue(assets.can_access_document("sarah.miller", "employee-handbook.pdf"))

    def test_aurora_metadata_is_read_only(self):
        metadata = assets.aurora_document_metadata(REPO_ROOT)
        self.assertTrue(metadata["asset_available"])
        self.assertFalse(metadata["download_available"])
        self.assertEqual(metadata["pdf_version"], "1.4")
        self.assertEqual(metadata["size_bytes"], 768)
        self.assertEqual(metadata["page_count"], 1)
        self.assertNotIn("content", metadata)


class TestEngineSlice(unittest.TestCase):
    def _run(self, auth=None, enable_api_001=True, seed="test-slice-1"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = Path(tmp.name)
        engine = AssessmentEngine(auth or _auth(), repo_root_path=REPO_ROOT,
                                  output_dir=out, enable_api_001=enable_api_001)
        job, summary = engine.run_slice(job_seed=seed)
        return job, summary, out

    def test_slice_completes_with_bola_finding(self):
        job, summary, _out = self._run()
        self.assertEqual(job.status, "completed")
        self.assertEqual(summary["findings"], 1)
        self.assertEqual(summary["finding_severities"]["high"], 1)
        self.assertEqual(len(summary["steps"]), 5)  # 4 steps + cleanup
        self.assertTrue(all(s["status"] == "completed" for s in summary["steps"]))

    def test_slice_writes_evidence_json(self):
        job, summary, out = self._run()
        evidence_path = Path(summary["evidence_path"])
        self.assertTrue(evidence_path.is_file())
        data = json.loads(evidence_path.read_text(encoding="utf-8"))
        self.assertEqual(data["job_id"], job.job_id)
        self.assertEqual(len(data["records"]), 4)
        bola = [r for r in data["records"] if r["step"] == "api_bola"][0]
        self.assertEqual(bola["severity"], "high")
        self.assertEqual(bola["validation_state"], "validated")
        self.assertEqual(bola["scenario_id"], "API-001")
        self.assertIn("CWE-639", bola["cwe"])
        self.assertIn("T1213", bola["mitre"])
        aurora = [r for r in data["records"] if r["step"] == "aurora_metadata"][0]
        self.assertIn("download_available=false", aurora["proof"])

    def test_every_step_writes_an_audit_event(self):
        job, _summary, _out = self._run()
        events = [e["event"] for e in job.audit_events]
        for expected in ("authentication_succeeded", "scenario_access_granted",
                         "engineering_catalogue_access", "document_metadata_checked",
                         "assessment_cleanup"):
            self.assertIn(expected, events)

    def test_api_001_disabled_by_default_blocks_bola_step(self):
        job, summary, _out = self._run(enable_api_001=False)
        self.assertEqual(job.status, "blocked")
        bola_step = [s for s in summary["steps"] if s["name"] == "api_bola"][0]
        self.assertEqual(bola_step["status"], "blocked")
        self.assertEqual(summary["findings"], 0)
        # Downstream steps are skipped: a blocked prerequisite stops the path.
        lin_step = [s for s in summary["steps"] if s["name"] == "lin01_catalogue"][0]
        self.assertEqual(lin_step["status"], "skipped")

    def test_out_of_scope_target_is_blocked_and_logged(self):
        auth = _auth(allowed_targets=("ferrow-web", "ferrow-api"))  # no lin01
        job, summary, _out = self._run(auth=auth)
        self.assertEqual(job.status, "blocked")
        self.assertTrue(any(e["event"] == "scope_violation_blocked" for e in job.audit_events))
        self.assertTrue(any("lin01" in err for err in job.errors))

    def test_deterministic_job_ids(self):
        self.assertEqual(deterministic_job_id("seed-a"), deterministic_job_id("seed-a"))
        self.assertNotEqual(deterministic_job_id("seed-a"), deterministic_job_id("seed-b"))
        job, _summary, _out = self._run(seed="seed-a")
        self.assertEqual(job.job_id, deterministic_job_id("seed-a"))


if __name__ == "__main__":
    unittest.main()
