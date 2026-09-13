"""Database and structured-log audit event helpers."""

import json

from sqlalchemy.orm import Session

from app.logging import log_event
from app.models import AuditLog, User


def record_audit_event(
    session: Session,
    event_type: str,
    result: str,
    source_ip: str | None,
    actor: User | None = None,
    resource_type: str | None = None,
    resource_id: str | None = None,
    detail: dict[str, str] | None = None,
    scenario_id: str | None = None,
) -> None:
    """Persist a safe audit event and mirror non-sensitive fields to stdout."""

    safe_detail = dict(detail or {})
    if scenario_id:
        safe_detail["scenario_id"] = scenario_id
    session.add(
        AuditLog(
            event_type=event_type,
            actor=actor.username if actor else None,
            actor_user_id=actor.id if actor else None,
            resource_type=resource_type,
            resource_id=resource_id,
            result=result,
            source_ip=source_ip,
            detail=json.dumps(safe_detail, sort_keys=True),
        )
    )
    log_event(
        "audit_event",
        audit_event=event_type,
        result=result,
        actor_user_id=actor.id if actor else None,
        resource_type=resource_type,
        resource_id=resource_id,
        source_ip=source_ip,
        scenario_id=scenario_id,
    )
