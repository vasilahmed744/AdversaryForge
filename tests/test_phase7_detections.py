"""Phase 7 detection tests — stdlib unittest only."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from assessment.detections import evaluate, load_rules, match_condition  # noqa: E402
from assessment.validation import benign_baseline_events  # noqa: E402


def slice_events():
    """Events the Phase 6 slice emits (same shape as the engine audit events)."""
    return [
        {"event": "authentication_succeeded", "actor": "sarah.miller", "result": "success"},
        {"event": "scenario_access_granted", "actor": "sarah.miller", "result": "simulated",
         "scenario_id": "API-001", "resource": "document"},
        {"event": "engineering_catalogue_access", "actor": "network_service", "result": "success",
         "host": "LIN01", "resource": "engineering_catalogue"},
        {"event": "request_completed", "result": "success", "path": "/v1/catalogue",
         "status_code": 200, "host": "LIN01"},
        {"event": "document_metadata_checked", "result": "success", "download_available": False},
    ]


class TestRuleLoading(unittest.TestCase):
    def test_all_rules_load_and_validate(self):
        rules = load_rules(repo_root=REPO_ROOT)
        self.assertEqual(len(rules), 9)
        ids = {r["id"] for r in rules}
        self.assertEqual(ids, {
            "DET-API-001", "DET-API-002", "DET-WEB-001", "DET-WEB-002",
            "DET-LIN-001", "DET-LIN-002", "DET-WIN-001", "DET-WIN-002",
            "DET-SIEM-001",
        })
        for rule in rules:
            for field in ("id", "name", "mitre", "severity", "log_source",
                          "condition", "expected_evidence"):
                self.assertIn(field, rule)

    def test_rule_files_are_valid_json_on_disk(self):
        for path in sorted((REPO_ROOT / "detections").rglob("*.json")):
            with self.subTest(rule=str(path.name)):
                json.loads(path.read_text(encoding="utf-8"))

    def test_malformed_rule_fails_loudly(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "DET-BAD-001.json"
            bad.write_text('{"id": "DET-BAD-001"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_rules(rules_dir=Path(tmp))

    def test_nine_rule_files_exist(self):
        # The audit found only empty .gitkeep files; Phase 7 adds 9 real rules.
        self.assertEqual(len(list((REPO_ROOT / "detections").rglob("*.json"))), 9)


class TestEvaluator(unittest.TestCase):
    def setUp(self):
        self.rules = load_rules(repo_root=REPO_ROOT)

    def test_bola_access_fires(self):
        fired = {d["rule_id"] for d in evaluate(slice_events(), self.rules)}
        self.assertIn("DET-API-001", fired)
        self.assertIn("DET-SIEM-001", fired)

    def test_catalogue_access_fires(self):
        fired = {d["rule_id"] for d in evaluate(slice_events(), self.rules)}
        self.assertIn("DET-LIN-001", fired)
        self.assertIn("DET-LIN-002", fired)

    def test_slice_fires_exactly_the_expected_four(self):
        fired = sorted({d["rule_id"] for d in evaluate(slice_events(), self.rules)})
        self.assertEqual(fired, ["DET-API-001", "DET-LIN-001", "DET-LIN-002", "DET-SIEM-001"])

    def test_benign_baseline_fires_nothing(self):
        self.assertEqual(evaluate(benign_baseline_events(), self.rules), [])

    def test_verbose_auth_error_rule_fires_on_synthetic_event(self):
        event = {"event": "scenario_verbose_auth_error", "scenario_id": "WEB-001",
                 "result": "simulated", "source": "127.0.0.1"}
        fired = {d["rule_id"] for d in evaluate([event], self.rules)}
        self.assertIn("DET-WEB-001", fired)

    def test_windows_rules_fire_on_synthetic_events(self):
        events = [
            {"event": "windows_security", "event_id": 4625, "result": "failure"},
            {"event": "windows_powershell", "event_id": 4104, "result": "success"},
        ]
        fired = {d["rule_id"] for d in evaluate(events, self.rules)}
        self.assertEqual(fired, {"DET-WIN-001", "DET-WIN-002"})

    def test_condition_language(self):
        event = {"event": "x", "user": "alice", "path": "/v1/catalogue", "code": 200}
        self.assertTrue(match_condition({"event": "x"}, event))
        self.assertFalse(match_condition({"event": "y"}, event))
        self.assertTrue(match_condition({"field": "user", "equals": "alice"}, event))
        self.assertTrue(match_condition({"field": "path", "contains": "catalogue"}, event))
        self.assertTrue(match_condition({"field": "code", "in": [200, 201]}, event))
        self.assertTrue(match_condition({"field": "user", "exists": True}, event))
        self.assertFalse(match_condition({"field": "nope", "exists": True}, event))
        self.assertTrue(match_condition(
            {"any": [{"field": "user", "equals": "bob"}, {"field": "user", "equals": "alice"}]}, event))


if __name__ == "__main__":
    unittest.main()
