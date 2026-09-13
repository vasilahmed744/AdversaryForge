"""Opaque server-side session authentication dependencies."""

from datetime import datetime, timezone

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit import record_audit_event
from app.database import get_session
from app.models import SessionRecord, User
from app.security import hash_session_token


SESSION_COOKIE_NAME = "af_session"


def request_source_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def get_current_user(
    request: Request,
    session: Session = Depends(get_session),
) -> User:
    """Resolve an active opaque session cookie to a server-authorized user."""

    raw_token = request.cookies.get(SESSION_COOKIE_NAME)
    source_ip = request_source_ip(request)
    if not raw_token:
        record_audit_event(session, "authentication_required", "denied", source_ip)
        session.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")

    active_session = session.scalar(
        select(SessionRecord).where(
            SessionRecord.session_hash == hash_session_token(raw_token),
            SessionRecord.expires_at > datetime.now(timezone.utc),
            SessionRecord.revoked_at.is_(None),
        )
    )
    if active_session is None:
        record_audit_event(session, "invalid_session", "denied", source_ip)
        session.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")

    user = session.get(User, active_session.user_id)
    if user is None or not user.is_active:
        record_audit_event(session, "inactive_session_user", "denied", source_ip)
        session.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return user


def require_roles(*allowed_roles: str):
    """Return a dependency enforcing server-side role membership."""

    def enforce(
        request: Request,
        session: Session = Depends(get_session),
        user: User = Depends(get_current_user),
    ) -> User:
        if user.role.name not in allowed_roles:
            record_audit_event(
                session,
                "authorization_denied",
                "denied",
                request_source_ip(request),
                actor=user,
                resource_type="role",
            )
            session.commit()
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return user

    return enforce
