# MITRE ATT&CK and OWASP mapping

Phase 3 adds disabled-by-default, lab-only Web/API validation scenarios. These mappings are intentionally limited to scenarios with a meaningful relationship.

| Technique ID | Technique name | Scenario | Detection source | Mitigation |
| --- | --- | --- | --- | --- |
| T1213 | Data from Information Repositories | API-001 | `scenario_access_granted` audit event | Shared document object authorization |
| T1087 | Account Discovery | API-002 | `scenario_data_exposure` audit event | Minimum-data directory response model |
| T1592.002 | Gather Victim Host Information: Software | CONFIG-001 | `scenario_configuration_disclosed` audit event | Remove/restrict diagnostics endpoint |

WEB-001 is not force-mapped because verbose error differences alone do not establish a meaningful ATT&CK technique relationship.

Future scenario rows will use the following fields: Technique ID, Technique Name, Scenario, Data Source, Detection, Mitigation, OWASP/API category where relevant, CWE, severity, business impact, and remediation. A mapping will be included only where it genuinely describes the implemented controlled scenario.
