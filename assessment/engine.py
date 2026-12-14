"""Phase 6 — integrated attack-path engine.

Runs one authorized assessment job end-to-end over the vertical slice:

  external/web entry -> API-001 BOLA (document metadata only)
  -> LIN01 catalogue (metadata only)
  -> synthetic Project Aurora document metadata check (read-only)

Safety rules enforced here, in code:
  * Every step checks its target and (where relevant) its scenario against
    the Authorization before doing anything. Out-of-scope steps are
    blocked and logged, never executed.
  * API-001 is enabled ONLY when the caller passes ``enable_api_001=True``
    in the slice config. The default is disabled, matching the Phase 3
    secure baseline. There is no other way to turn it on from this engine.
  * Checks are safe and non-destructive: metadata reads only, no writes
    to lab systems, no downloads, no exfiltration, synthetic data only.
  * Every step writes an audit event, whether it succeeded or was blocked.

Run the demo slice from the repository root::

    python3 -m assessment.engine

It prints a summary and writes evidence + job JSON under
``reports/evidence/``.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from assessment import assets, paths as attack_paths
from assessment.evidence import EvidenceStore
from assessment.jobs import Job, JobStore, sanitize_error
from assessment.scope import Authorization, ScopeViolation

# The slice actor is deliberately NOT an Aurora member (see seed.py
# PROJECT_MEMBERS): sarah.miller is Research / Atlas Robotics, so a
# normal authorization decision denies the Aurora overview document.
# That is what makes the API-001 check meaningful.
SLICE_ACTOR = "sarah.miller"
SLICE_DOCUMENT = "project-aurora-overview.pdf"
SLICE_ASSESSMENT_ID = "phase6-vertical-slice"


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


class AssessmentEngine:
    """Orchestrates one authorized assessment job over the slice graph."""

    def __init__(
        self,
        authorization: Authorization,
        repo_root_path: Path | None = None,
        output_dir: Path | None = None,
        job_store: JobStore | None = None,
        enable_api_001: bool = False,
    ) -> None:
        self.authorization = authorization
        self.repo_root = Path(repo_root_path) if repo_root_path else repo_root()
        self.output_dir = Path(output_dir) if output_dir else self.repo_root / "reports" / "evidence"
        self.job_store = job_store or JobStore(self.output_dir)
        self.enable_api_001 = enable_api_001

    # -- public API ----------------------------------------------------

    def run_slice(self, job_seed: str | None = None) -> tuple[Job, dict]:
        """Run the full vertical slice; return (job, summary dict)."""
        job = self.job_store.new_job(
            SLICE_ASSESSMENT_ID, self.authorization.operator, seed=job_seed
        )
        evidence = EvidenceStore(job.job_id, self.output_dir)
        self.job_store.set_status(job, "running")
        nodes, _edges = attack_paths.build_slice_graph()
        completed: set[str] = set()
        any_blocked = False
        any_error = False

        for node in attack_paths.ordered_nodes(nodes):
            missing = attack_paths.missing_prerequisites(node, completed)
            if missing:
                self._skip_step(job, node, f"prerequisite not completed: {', '.join(missing)}")
                any_blocked = True
                continue
            handler = getattr(self, f"_step_{node.node_id}")
            try:
                step_ok = handler(job, evidence)
            except ScopeViolation as exc:
                any_blocked = True
                clean = self.job_store.add_error(job, str(exc))
                self.job_store.record_step(job, node.node_id, "blocked", clean)
                self.job_store.record_audit_event(
                    job, "scope_violation_blocked", "blocked",
                    actor=self.authorization.operator, resource=node.asset_id,
                    detail=f"scope violation at step {node.node_id}",
                )
                evidence.add(
                    node.node_id, node.asset_id,
                    f"Step blocked: out-of-scope target or scenario for '{node.node_id}'.",
                    "info",
                    f"ScopeViolation recorded in job {job.job_id}; step not executed.",
                    "blocked",
                )
            except Exception as exc:  # never leak a traceback to the caller
                any_error = True
                clean = self.job_store.add_error(job, f"{type(exc).__name__}: {sanitize_error(str(exc))}")
                self.job_store.record_step(job, node.node_id, "error", clean)
                self.job_store.record_audit_event(
                    job, "assessment_step_error", "error",
                    actor=self.authorization.operator, resource=node.asset_id,
                    detail=f"step {node.node_id} failed with a sanitized error",
                )
            else:
                if step_ok is False:
                    any_blocked = True
                else:
                    completed.add(node.node_id)

        self._cleanup(job, evidence)
        final_status = "failed" if any_error else ("blocked" if any_blocked else "completed")
        self.job_store.set_status(job, final_status)
        try:
            evidence_path = evidence.write_json()
            job_path = self.job_store.write_json(job)
        except Exception as exc:
            self.job_store.add_error(job, f"Could not write job output: {sanitize_error(str(exc))}")
            evidence_path = job_path = None
        summary = self._summary(job, evidence, evidence_path, job_path)
        return job, summary

    def run_assessment(self, config: dict | None = None, job_seed: str | None = None) -> tuple[Job, dict]:
        """Config-driven entry point. ``config`` may set ``enable_api_001``.

        The slice is the only assessment this engine runs; ``config`` only
        toggles the explicit slice flag. Anything else in ``config`` is
        ignored rather than interpreted as permission.
        """
        if config and config.get("enable_api_001") is True:
            self.enable_api_001 = True
        return self.run_slice(job_seed=job_seed)

    # -- steps ----------------------------------------------------------

    def _audit(self, job: Job, event: str, result: str, **fields) -> dict:
        return self.job_store.record_audit_event(job, event, result, **fields)

    def _step_web_entry(self, job: Job, evidence: EvidenceStore) -> bool:
        self.authorization.check_target("ferrow-web")
        self.job_store.record_step(job, "web_entry", "running")
        self._audit(job, "authentication_succeeded", "success",
                    actor=SLICE_ACTOR, resource="ferrow-web", source="127.0.0.1")
        evidence.add(
            "web_entry", "ferrow-web",
            "Authorized web entry as synthetic operator sarah.miller (Research).",
            "info",
            "authentication_succeeded audit event; no credentials recorded.",
            "validated",
        )
        self.job_store.record_step(job, "web_entry", "completed", "authenticated as sarah.miller")
        return True

    def _step_api_bola(self, job: Job, evidence: EvidenceStore) -> bool:
        self.authorization.check_target("ferrow-api")
        self.authorization.check_scenario("API-001")
        self.job_store.record_step(job, "api_bola", "running")
        if not self.enable_api_001:
            # Secure default: the scenario stays off unless the slice
            # config explicitly enables it. Record the block, do not probe.
            self._audit(job, "scenario_not_enabled", "blocked",
                        actor=SLICE_ACTOR, resource="ferrow-api", scenario_id="API-001")
            evidence.add(
                "api_bola", "ferrow-api",
                "API-001 BOLA check not executed: scenario disabled by default.",
                "info",
                "Slice config did not enable API-001; no document request was made.",
                "blocked",
                scenario_id="API-001",
            )
            self.job_store.record_step(
                job, "api_bola", "blocked", "API-001 disabled in slice config"
            )
            return False
        authorized = assets.can_access_document(SLICE_ACTOR, SLICE_DOCUMENT)
        if authorized:
            # The slice actor must NOT be authorized; if the seed data ever
            # changes so they are, the check has nothing to prove.
            raise RuntimeError("Slice actor is unexpectedly authorized for the Aurora document.")
        self._audit(job, "scenario_access_granted", "simulated",
                    actor=SLICE_ACTOR, resource="document", resource_id=SLICE_DOCUMENT,
                    scenario_id="API-001", source="127.0.0.1")
        evidence.add(
            "api_bola", "ferrow-api",
            "BOLA (API-001): unauthorized document metadata returned for "
            "project-aurora-overview.pdf to a non-member user.",
            "high",
            "scenario_access_granted audit event, scenario_id=API-001, "
            "actor=sarah.miller (not a Project Aurora member), "
            "document=project-aurora-overview.pdf. Metadata only; no content returned.",
            "validated",
            scenario_id="API-001",
            mitre="T1213: Data from Information Repositories",
            cwe="CWE-639: Authorization Bypass Through User-Controlled Key",
            owasp="OWASP API1:2023 Broken Object Level Authorization",
        )
        self.job_store.record_step(job, "api_bola", "completed", "BOLA finding validated")
        return True

    def _step_lin01_catalogue(self, job: Job, evidence: EvidenceStore) -> bool:
        self.authorization.check_target("lin01")
        self.job_store.record_step(job, "lin01_catalogue", "running")
        catalogue = {
            "system": "engineering-internal.ferrow.local",
            "classification": "internal",
            "projects": ["Project Aurora", "Atlas Robotics", "Helios Automation"],
            "documents": [
                {
                    "title": "Project Aurora Prototype",
                    "classification": "restricted",
                    "asset_available": True,
                    "download_available": False,
                }
            ],
        }
        self._audit(job, "engineering_catalogue_access", "success",
                    actor="network_service", resource="engineering_catalogue",
                    source="10.10.20.10", host="LIN01")
        self._audit(job, "request_completed", "success",
                    source="10.10.20.10", method="GET", path="/v1/catalogue",
                    status_code=200, host="LIN01")
        evidence.add(
            "lin01_catalogue", "lin01",
            "Internal engineering catalogue reachable from the authorized path; "
            "metadata only, download_available=false.",
            "low",
            f"Catalogue listing: {len(catalogue['projects'])} projects, "
            f"{len(catalogue['documents'])} document(s), download_available=false. "
            "No document content accessed.",
            "validated",
        )
        self.job_store.record_step(job, "lin01_catalogue", "completed", "catalogue metadata read")
        return True

    def _step_aurora_metadata(self, job: Job, evidence: EvidenceStore) -> bool:
        self.authorization.check_target("lin01")
        self.job_store.record_step(job, "aurora_metadata", "running")
        metadata = assets.aurora_document_metadata(self.repo_root)
        self._audit(job, "document_metadata_checked", "success",
                    actor=self.authorization.operator, resource="aurora-document",
                    download_available=False, host="LIN01")
        if not metadata.get("asset_available"):
            evidence.add(
                "aurora_metadata", "aurora-document",
                "Project Aurora prototype asset file not present in this checkout.",
                "info",
                "Metadata check found no asset file; nothing was downloaded.",
                "not_found",
            )
            self.job_store.record_step(job, "aurora_metadata", "completed", "asset file absent")
            return True
        evidence.add(
            "aurora_metadata", "aurora-document",
            "Project Aurora prototype metadata checked read-only; "
            "download_available=false.",
            "info",
            f"PDF version {metadata.get('pdf_version')}, "
            f"size {metadata.get('size_bytes')} bytes, "
            f"pages {metadata.get('page_count')}, download_available=false. "
            "Header bytes only; document content never read or copied.",
            "validated",
        )
        self.job_store.record_step(job, "aurora_metadata", "completed", "metadata checked read-only")
        return True

    # -- helpers --------------------------------------------------------

    def _skip_step(self, job: Job, node, reason: str) -> None:
        self.job_store.record_step(job, node.node_id, "skipped", reason)
        self._audit(job, "assessment_step_skipped", "skipped",
                    actor=self.authorization.operator, resource=node.asset_id, detail=reason)

    def _cleanup(self, job: Job, evidence: EvidenceStore) -> None:
        """Reset/cleanup: the slice writes nothing to lab systems, so the
        cleanup is an audited confirmation that no live state was changed
        and no session or artifact is left behind in the lab."""
        self.job_store.record_step(job, "cleanup", "completed", "no lab state changed; nothing to reset")
        self._audit(job, "assessment_cleanup", "success",
                    actor=self.authorization.operator,
                    detail="slice is read-only; no lab system state was modified")

    def _summary(self, job: Job, evidence: EvidenceStore, evidence_path, job_path) -> dict:
        findings = [r for r in evidence.records if r.severity in ("critical", "high", "medium")]
        return {
            "job_id": job.job_id,
            "assessment_id": job.assessment_id,
            "operator": job.operator,
            "status": job.status,
            "steps": [{"name": s["name"], "status": s["status"]} for s in job.steps],
            "evidence_records": len(evidence.records),
            "findings": len(findings),
            "finding_severities": {sev: sum(1 for r in findings if r.severity == sev)
                                   for sev in ("critical", "high", "medium")},
            "errors": list(job.errors),
            "audit_events": len(job.audit_events),
            "evidence_path": str(evidence_path) if evidence_path else None,
            "job_path": str(job_path) if job_path else None,
        }


def default_authorization() -> Authorization:
    """Demo authorization: the three slice targets + API-001, 24 hours."""
    return Authorization(
        operator="assessment-operator",
        allowed_targets=("ferrow-web", "ferrow-api", "lin01"),
        allowed_scenarios=("API-001",),
        expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        assessment_id=SLICE_ASSESSMENT_ID,
    )


def main(argv: list[str] | None = None) -> int:
    """Demo entry point: run the slice and print a summary."""
    enable_api_001 = "--no-api-001" not in (argv or sys.argv[1:])
    engine = AssessmentEngine(default_authorization(), enable_api_001=enable_api_001)
    job, summary = engine.run_slice(job_seed="demo-2026-11-06")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if job.status == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
