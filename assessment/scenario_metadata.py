"""Shared scenario metadata for the assessment package.

Loads the Phase 3 scenario registry (``infra/docker/api/app/scenarios.py``)
by file location so the stdlib-only engine never imports the FastAPI app.
Falls back to an embedded copy of the same metadata if the registry file
is absent, so reporting still works on a partial checkout. The registry
file is the authoritative source when present.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

_FALLBACK = (
    {
        "scenario_id": "API-001",
        "name": "Broken Object-Level Authorization",
        "cwe": "CWE-639: Authorization Bypass Through User-Controlled Key",
        "owasp": "OWASP API1:2023 Broken Object Level Authorization",
        "mitre": "T1213: Data from Information Repositories",
        "remediation": "Require the shared object-level authorization check on every document retrieval path.",
    },
    {
        "scenario_id": "API-002",
        "name": "Excessive Employee Data Exposure",
        "cwe": "CWE-200: Exposure of Sensitive Information to an Unauthorized Actor",
        "owasp": "OWASP API3:2023 Broken Object Property Level Authorization",
        "mitre": "T1087: Account Discovery",
        "remediation": "Use a minimum-data response model and separately authorize operational data consumers.",
    },
    {
        "scenario_id": "CONFIG-001",
        "name": "Development Configuration Disclosure",
        "cwe": "CWE-200: Exposure of Sensitive Information to an Unauthorized Actor",
        "owasp": "OWASP API8:2023 Security Misconfiguration",
        "mitre": "T1592.002: Gather Victim Host Information: Software",
        "remediation": "Remove development diagnostics from production builds or require privileged access with allowlisted output.",
    },
    {
        "scenario_id": "WEB-001",
        "name": "Verbose Authentication Errors",
        "cwe": "CWE-204: Observable Response Discrepancy",
        "owasp": "OWASP A07:2021 Identification and Authentication Failures",
        "mitre": None,
        "remediation": "Use a generic authentication failure response and retain detailed reasons only in protected audit logs.",
    },
)


def _load_from_registry(repo_root: Path) -> list[dict] | None:
    registry = Path(repo_root) / "infra/docker/api/app/scenarios.py"
    if not registry.is_file():
        return None
    spec = importlib.util.spec_from_file_location("adversaryforge_scenarios", registry)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    scenarios = []
    for item in module.SCENARIOS:
        scenarios.append(
            {
                "scenario_id": item.scenario_id,
                "name": item.name,
                "cwe": item.cwe,
                "owasp": item.owasp,
                "mitre": item.mitre,
                "remediation": item.remediation,
            }
        )
    return scenarios


def load_scenarios(repo_root: Path | None = None) -> list[dict]:
    """Return scenario metadata, preferring the Phase 3 registry file."""
    root = Path(repo_root) if repo_root else Path(__file__).resolve().parents[1]
    try:
        loaded = _load_from_registry(root)
    except Exception:
        loaded = None
    if loaded:
        return loaded
    return [dict(item) for item in _FALLBACK]


def get_scenario(scenario_id: str, repo_root: Path | None = None) -> dict | None:
    for scenario in load_scenarios(repo_root):
        if scenario["scenario_id"] == scenario_id:
            return scenario
    return None
