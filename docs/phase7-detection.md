# Phase 7 — detection engineering (SIEM/telemetry)

Phase 7 adds real detection rules and a stdlib evaluator. It does **not**
deploy or integrate Wazuh or any SIEM — no collector, forwarder, or SIEM
service is installed or running here. Rules are evaluated locally by
`assessment/detections.py` over structured log events.

## Rules

Rules live in `detections/<source>/<RULE-ID>.json`, one rule per file,
each with `id`, `name`, `mitre`, `severity`, `log_source`, `condition`,
and `expected_evidence` (plus `cwe`/`owasp`/`remediation` where they apply):

| Rule | Source | What it fires on |
| --- | --- | --- |
| DET-API-001 | api | BOLA — `scenario_access_granted`, API-001, result simulated |
| DET-API-002 | api | Excessive data exposure — `scenario_data_exposure`, API-002 |
| DET-WEB-001 | web | Verbose auth errors — `scenario_verbose_auth_error`, WEB-001 |
| DET-WEB-002 | web | Authorization denied on a protected resource |
| DET-LIN-001 | linux | LIN01 engineering catalogue accessed |
| DET-LIN-002 | linux | LIN01 catalogue HTTP request completed (200) |
| DET-WIN-001 | windows | Windows failed logon (Event ID 4625) |
| DET-WIN-002 | windows | PowerShell script-block event (Event ID 4104) |
| DET-SIEM-001 | siem | Any simulated scenario audit event (scenario_id present) |

## What fires on the Phase 6 slice

DET-API-001, DET-LIN-001, DET-LIN-002, and DET-SIEM-001 fire on the
slice's emitted events. DET-WEB-001 does not fire in the slice because
WEB-001 is not enabled there; it is tested with a synthetic event in
`tests/test_phase7_detections.py`. DET-WIN-001/DET-WIN-002 are defined
for future Windows collection — no Windows logs are ingested yet, so
they cannot fire here.

## Benign baseline

Normal authorized activity (successful login + authorized project and
document access as an Aurora member) fires **no** rule. This is asserted
in the Phase 8 harness and in `tests/test_phase7_detections.py`.

## Wazuh notes

Wazuh-compatible rule intent is documented in each rule file
(`log_source`, MITRE technique, expected evidence), so the same
conditions can be transcribed into Wazuh rules later. Wazuh itself is
**not** installed, integrated, or running in this repository — do not
claim otherwise.

## Evaluator

`assessment/detections.py` loads and validates every rule file
(missing fields or bad JSON fail loudly), matches events with a small
condition language (`event`, `field equals/exists/contains/in`,
`all`/`any`), and emits one detection per (rule, event) match. It is
per-event only: multi-event correlation is not implemented and is noted
as future work in the Windows rules.
