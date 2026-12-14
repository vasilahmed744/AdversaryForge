"""Phase 6 — job tracking: id, status, steps, errors, audit events.

Job ids are deterministic when a ``seed`` is given (UUID v5), so test
runs are reproducible. Error messages are sanitized before storage:
absolute filesystem paths are replaced so internal paths never leak
into user-facing output.
"""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

JOB_STATUSES = ("pending", "running", "completed", "blocked", "failed")
STEP_STATUSES = ("pending", "running", "completed", "blocked", "skipped", "error")

_PATH_RE = re.compile(r"(?:/[^/\s:]+)+/?")


def sanitize_error(message: str) -> str:
    """Replace absolute filesystem paths in an error message with [path]."""
    return _PATH_RE.sub("[path]", str(message))


def deterministic_job_id(seed: str) -> str:
    """Stable job id for a seed, e.g. ``job-9f2c1a7b4e01``."""
    return f"job-{uuid.uuid5(uuid.NAMESPACE_URL, f'adversaryforge:{seed}').hex[:12]}"


@dataclass
class Job:
    job_id: str
    assessment_id: str
    operator: str
    status: str = "pending"
    steps: list[dict] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    audit_events: list[dict] = field(default_factory=list)
    created_at: str = ""
    completed_at: str | None = None

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "assessment_id": self.assessment_id,
            "operator": self.operator,
            "status": self.status,
            "steps": self.steps,
            "errors": self.errors,
            "audit_events": self.audit_events,
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }


class JobStore:
    """In-memory job tracking with optional JSON persistence."""

    def __init__(self, output_dir: Path | None = None) -> None:
        self.output_dir = Path(output_dir) if output_dir else None
        self.jobs: dict[str, Job] = {}

    def new_job(self, assessment_id: str, operator: str, seed: str | None = None) -> Job:
        job_id = deterministic_job_id(seed) if seed else f"job-{uuid.uuid4().hex[:12]}"
        job = Job(
            job_id=job_id,
            assessment_id=assessment_id,
            operator=operator,
            status="pending",
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        self.jobs[job_id] = job
        return job

    def set_status(self, job: Job, status: str) -> None:
        if status not in JOB_STATUSES:
            raise ValueError(f"Unknown job status '{status}'; expected one of {JOB_STATUSES}.")
        job.status = status
        if status in ("completed", "blocked", "failed"):
            job.completed_at = datetime.now(timezone.utc).isoformat()

    def record_step(self, job: Job, name: str, status: str, detail: str = "") -> dict:
        if status not in STEP_STATUSES:
            raise ValueError(f"Unknown step status '{status}'; expected one of {STEP_STATUSES}.")
        step = {
            "name": name,
            "status": status,
            "detail": detail,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        # One entry per step: a "running" entry is updated in place when
        # the step reaches its final status, so the job reads as a step
        # list rather than an event log.
        for existing in reversed(job.steps):
            if existing["name"] == name and existing["status"] == "running":
                existing.update(step)
                return existing
        job.steps.append(step)
        return step

    def add_error(self, job: Job, message: str) -> str:
        clean = sanitize_error(message)
        job.errors.append(clean)
        return clean

    def record_audit_event(self, job: Job, event: str, result: str, **fields) -> dict:
        """Append one audit event in the existing JSON-log shape.

        Fields mirror ``infra/docker/api/app/logging.py``: timestamp,
        service, event, plus caller-supplied safe fields. No credentials,
        tokens, request bodies, or document contents are recorded.
        """
        audit_event = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "service": "adversaryforge-assessment",
            "job_id": job.job_id,
            "event": event,
            "result": result,
            **fields,
        }
        job.audit_events.append(audit_event)
        return audit_event

    def write_json(self, job: Job) -> Path:
        if self.output_dir is None:
            raise ValueError("JobStore has no output_dir; cannot write JSON.")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{job.job_id}-job.json"
        path.write_text(json.dumps(job.to_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return path
