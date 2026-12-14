# Detections

Phase 7 provides real detection rules in `detections/<source>/<RULE-ID>.json`
(one rule per file: `id`, `name`, `mitre`, `severity`, `log_source`,
`condition`, `expected_evidence`) and a stdlib evaluator in
`assessment/detections.py`.

Rules DET-API-001, DET-LIN-001, DET-LIN-002, and DET-SIEM-001 fire on
the Phase 6 slice activity. Windows rules (DET-WIN-001, DET-WIN-002)
are defined for future collection; no Windows logs are ingested yet.

Wazuh is **not** installed or integrated here — rule intent is
documented Wazuh-compatibly (log source, MITRE, expected evidence) for
later transcription. See [the Phase 7 guide](../docs/phase7-detection.md).
