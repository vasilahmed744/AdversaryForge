"""Phase 6 — evidence store: JSON records for every assessment finding.

Evidence is append-only in memory and persisted as one JSON file per job.
Each record carries the step, asset, finding, severity, proof, and a
validation state (``validated`` / ``unvalidated`` / ``blocked`` /
``not_found``). No document contents, credentials, tokens, or secrets
are ever stored as evidence.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

SEVERITIES = ("critical", "high", "medium", "low", "info")
VALIDATION_STATES = ("validated", "unvalidated", "blocked", "not_found")


@dataclass
class EvidenceRecord:
    record_id: str
    job_id: str
    timestamp: str
    step: str
    asset: str
    finding: str
    severity: str
    proof: str
    validation_state: str
    scenario_id: str | None = None
    mitre: str | None = None
    cwe: str | None = None
    owasp: str | None = None

    def to_dict(self) -> dict:
        return {
            "record_id": self.record_id,
            "job_id": self.job_id,
            "timestamp": self.timestamp,
            "step": self.step,
            "asset": self.asset,
            "finding": self.finding,
            "severity": self.severity,
            "proof": self.proof,
            "validation_state": self.validation_state,
            "scenario_id": self.scenario_id,
            "mitre": self.mitre,
            "cwe": self.cwe,
            "owasp": self.owasp,
        }


class EvidenceStore:
    """Collects evidence records for one job and writes them as JSON."""

    def __init__(self, job_id: str, output_dir: Path | None = None) -> None:
        self.job_id = job_id
        self.output_dir = Path(output_dir) if output_dir else None
        self.records: list[EvidenceRecord] = []

    def add(
        self,
        step: str,
        asset: str,
        finding: str,
        severity: str,
        proof: str,
        validation_state: str,
        scenario_id: str | None = None,
        mitre: str | None = None,
        cwe: str | None = None,
        owasp: str | None = None,
        timestamp: str | None = None,
    ) -> EvidenceRecord:
        if severity not in SEVERITIES:
            raise ValueError(f"Unknown severity '{severity}'; expected one of {SEVERITIES}.")
        if validation_state not in VALIDATION_STATES:
            raise ValueError(
                f"Unknown validation_state '{validation_state}'; expected one of {VALIDATION_STATES}."
            )
        record = EvidenceRecord(
            record_id=f"{self.job_id}-ev-{len(self.records) + 1:03d}",
            job_id=self.job_id,
            timestamp=timestamp or datetime.now(timezone.utc).isoformat(),
            step=step,
            asset=asset,
            finding=finding,
            severity=severity,
            proof=proof,
            validation_state=validation_state,
            scenario_id=scenario_id,
            mitre=mitre,
            cwe=cwe,
            owasp=owasp,
        )
        self.records.append(record)
        return record

    def to_dict(self) -> dict:
        return {"job_id": self.job_id, "records": [r.to_dict() for r in self.records]}

    def write_json(self) -> Path:
        """Write ``<output_dir>/<job_id>-evidence.json`` and return its path."""
        if self.output_dir is None:
            raise ValueError("EvidenceStore has no output_dir; cannot write JSON.")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{self.job_id}-evidence.json"
        path.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return path
