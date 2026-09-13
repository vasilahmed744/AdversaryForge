"""Central registry for explicit, lab-only Phase 3 security scenarios."""

from dataclasses import asdict, dataclass
import os


@dataclass(frozen=True)
class ScenarioDefinition:
    scenario_id: str
    name: str
    category: str
    environment_flag: str
    description: str
    root_cause: str
    affected_component: str
    impact: str
    remediation: str
    cwe: str
    owasp: str
    telemetry: str
    mitre: str | None


SCENARIOS = (
    ScenarioDefinition(
        scenario_id="API-001",
        name="Broken Object-Level Authorization",
        category="API authorization",
        environment_flag="AF_SCENARIO_API_001",
        description="Only direct retrieval of a document by ID skips the normal object authorization decision.",
        root_cause="A legacy document-detail handler bypasses the shared authorization helper.",
        affected_component="GET /api/documents/{document_id}",
        impact="An authenticated user with a known synthetic document ID may read unauthorized document metadata.",
        remediation="Require the shared object-level authorization check on every document retrieval path.",
        cwe="CWE-639: Authorization Bypass Through User-Controlled Key",
        owasp="OWASP API1:2023 Broken Object Level Authorization",
        telemetry="scenario_access_granted audit event with scenario ID, actor, document ID, result, and source IP",
        mitre="T1213: Data from Information Repositories",
    ),
    ScenarioDefinition(
        scenario_id="API-002",
        name="Excessive Employee Data Exposure",
        category="API data exposure",
        environment_flag="AF_SCENARIO_API_002",
        description="The authenticated directory adds synthetic operational metadata beyond normal internal directory fields.",
        root_cause="A convenience response model includes fields intended only for internal operational tooling.",
        affected_component="GET /api/employees",
        impact="Authenticated users receive unnecessary synthetic workforce operational context.",
        remediation="Use a minimum-data response model and separately authorize operational data consumers.",
        cwe="CWE-200: Exposure of Sensitive Information to an Unauthorized Actor",
        owasp="OWASP API3:2023 Broken Object Property Level Authorization",
        telemetry="scenario_data_exposure audit event with scenario ID, actor, directory resource, result, and source IP",
        mitre="T1087: Account Discovery",
    ),
    ScenarioDefinition(
        scenario_id="CONFIG-001",
        name="Development Configuration Disclosure",
        category="Security misconfiguration",
        environment_flag="AF_SCENARIO_CONFIG_001",
        description="A development diagnostics endpoint exposes lab-safe, synthetic operational metadata when enabled.",
        root_cause="A deployment retained a development diagnostics route without production access controls.",
        affected_component="GET /api/diagnostics/development",
        impact="An unauthenticated requester can learn non-secret lab application metadata and scenario identifiers.",
        remediation="Remove development diagnostics from production builds or require privileged access with allowlisted output.",
        cwe="CWE-200: Exposure of Sensitive Information to an Unauthorized Actor",
        owasp="OWASP API8:2023 Security Misconfiguration",
        telemetry="scenario_configuration_disclosed audit event with scenario ID, no actor, resource, result, and source IP",
        mitre="T1592.002: Gather Victim Host Information: Software",
    ),
    ScenarioDefinition(
        scenario_id="WEB-001",
        name="Verbose Authentication Errors",
        category="Authentication response handling",
        environment_flag="AF_SCENARIO_WEB_001",
        description="The login endpoint distinguishes an unknown username from an incorrect password.",
        root_cause="A legacy user-experience requirement exposes authentication-state differences in error messages.",
        affected_component="POST /api/auth/login",
        impact="An unauthenticated requester may validate whether a synthetic username exists.",
        remediation="Use a generic authentication failure response and retain detailed reasons only in protected audit logs.",
        cwe="CWE-204: Observable Response Discrepancy",
        owasp="OWASP A07:2021 Identification and Authentication Failures",
        telemetry="scenario_verbose_auth_error audit event with scenario ID, result, and source IP; no password is logged",
        mitre=None,
    ),
)

_BY_ID = {scenario.scenario_id: scenario for scenario in SCENARIOS}

EMPLOYEE_OPERATIONAL_METADATA = {
    "linda.chen": {"workstream": "Aurora controls", "support_rotation": "engineering-design"},
    "daniel.price": {"workstream": "infrastructure services", "support_rotation": "platform-operations"},
    "sarah.miller": {"workstream": "robotics research", "support_rotation": "research-review"},
}


def _flag_is_true(value: str | None) -> bool:
    return (value or "false").strip().lower() in {"1", "true", "yes", "on"}


def is_enabled(scenario_id: str) -> bool:
    """Read the current explicit lab configuration for one registered scenario."""

    return _flag_is_true(os.getenv(_BY_ID[scenario_id].environment_flag))


def status_records() -> list[dict[str, object]]:
    """Return safe scenario metadata for the administrator-only status endpoint."""

    records = []
    for scenario in SCENARIOS:
        record = asdict(scenario)
        record["enabled"] = is_enabled(scenario.scenario_id)
        records.append(record)
    return records


def safe_development_metadata() -> dict[str, object]:
    """Return deliberately synthetic metadata; never mirror actual environment state."""

    return {
        "service": "adversaryforge-api",
        "deployment_profile": "ferrow-training-development",
        "build_channel": "lab-safe",
        "diagnostics": ["request-telemetry", "scenario-registry"],
        "available_scenario_ids": [scenario.scenario_id for scenario in SCENARIOS],
        "contains_secrets": False,
    }
