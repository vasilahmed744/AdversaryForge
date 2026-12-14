"""Phase 7 — detection rules (JSON) and a stdlib evaluator.

Rules live in ``detections/<source>/<RULE-ID>.json`` with the fields:
``id``, ``name``, ``mitre``, ``severity``, ``log_source``, ``condition``,
``expected_evidence``. The evaluator ingests structured log events
(dicts in the existing JSON-log / ``audit_logs`` shape) and emits one
detection per (rule, event) match. No aggregation or correlation across
events is claimed: rules that need multi-event correlation are noted as
such in their rule file and are NOT implemented here.

Condition language (recursive):
  {"event": "<event name>"}                         — event name equals
  {"field": "<name>", "equals": <value>}            — field equals value
  {"field": "<name>", "exists": true}               — field is present
  {"field": "<name>", "contains": "<substring>"}    — substring in str(field)
  {"field": "<name>", "in": [<values>]}             — field is one of values
  {"all": [<conditions>]}                           — every sub-condition
  {"any": [<conditions>]}                           — at least one
"""

from __future__ import annotations

import json
from pathlib import Path

REQUIRED_FIELDS = ("id", "name", "mitre", "severity", "log_source", "condition", "expected_evidence")
SEVERITIES = ("critical", "high", "medium", "low", "info")


def default_rules_dir(repo_root: Path | None = None) -> Path:
    root = Path(repo_root) if repo_root else Path(__file__).resolve().parents[1]
    return root / "detections"


def load_rules(rules_dir: Path | None = None, repo_root: Path | None = None) -> list[dict]:
    """Load and validate every ``*.json`` rule under ``rules_dir``.

    Raises ValueError naming the file (not its full path) when a rule is
    malformed, so a bad rule fails loudly instead of silently not firing.
    """
    directory = Path(rules_dir) if rules_dir else default_rules_dir(repo_root)
    rules: list[dict] = []
    for path in sorted(directory.rglob("*.json")):
        try:
            rule = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Detection rule file '{path.name}' is not valid JSON: {exc}") from exc
        missing = [field for field in REQUIRED_FIELDS if field not in rule]
        if missing:
            raise ValueError(f"Detection rule file '{path.name}' is missing fields: {missing}")
        if rule["severity"] not in SEVERITIES:
            raise ValueError(f"Detection rule '{rule['id']}' has unknown severity '{rule['severity']}'.")
        if not isinstance(rule["condition"], dict):
            raise ValueError(f"Detection rule '{rule['id']}' has a non-object condition.")
        rule["_source_file"] = path.name
        rules.append(rule)
    rules.sort(key=lambda rule: rule["id"])
    return rules


def match_condition(condition: dict, event: dict) -> bool:
    """Return True when ``event`` satisfies ``condition``."""
    if "event" in condition:
        if event.get("event") != condition["event"]:
            return False
    if "field" in condition:
        value = event.get(condition["field"], None)
        if "equals" in condition and value != condition["equals"]:
            return False
        if condition.get("exists") is True and condition["field"] not in event:
            return False
        if "contains" in condition:
            if not isinstance(value, str) or condition["contains"] not in value:
                return False
        if "in" in condition and value not in condition["in"]:
            return False
    if "all" in condition:
        if not all(match_condition(sub, event) for sub in condition["all"]):
            return False
    if "any" in condition:
        if not any(match_condition(sub, event) for sub in condition["any"]):
            return False
    return True


def evaluate(events: list[dict], rules: list[dict]) -> list[dict]:
    """Evaluate ``rules`` over ``events``; return one detection per match."""
    detections: list[dict] = []
    for index, event in enumerate(events):
        if not isinstance(event, dict):
            continue
        for rule in rules:
            if match_condition(rule["condition"], event):
                detections.append(
                    {
                        "rule_id": rule["id"],
                        "name": rule["name"],
                        "severity": rule["severity"],
                        "mitre": rule["mitre"],
                        "log_source": rule["log_source"],
                        "expected_evidence": rule["expected_evidence"],
                        "event_index": index,
                        "event": event.get("event"),
                        "actor": event.get("actor"),
                        "resource": event.get("resource"),
                        "scenario_id": event.get("scenario_id"),
                    }
                )
    return detections
