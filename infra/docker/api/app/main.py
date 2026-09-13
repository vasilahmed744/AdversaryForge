"""Secure Phase 2 API surface for the Ferrow Dynamics employee platform."""

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from time import perf_counter

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit import record_audit_event
from app.auth import SESSION_COOKIE_NAME, get_current_user, request_source_ip, require_roles
from app.authorization import (
    authorized_documents,
    authorized_projects,
    can_access_document,
    can_access_project,
)
from app.config import settings
from app.database import Base, SessionLocal, engine, get_session
from app.logging import configure_logging, log_event
from app.migrations import apply_phase_two_migrations
from app.models import AuditLog, Department, Document, Employee, Project, SessionRecord, User
from app.schemas import (
    AuditLogResponse,
    CompanyResponse,
    DepartmentResponse,
    DocumentResponse,
    EmployeeResponse,
    InternalEmployeeResponse,
    LoginRequest,
    LoginResponse,
    MeResponse,
    NewsItem,
    ProfileResponse,
    ProjectResponse,
    ScenarioStatusResponse,
)
from app.scenarios import EMPLOYEE_OPERATIONAL_METADATA, is_enabled, safe_development_metadata, status_records
from app.security import hash_session_token, new_session_token, verify_password
from app.seed import seed_phase_two


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create/upgrade the local schema and seed synthetic enterprise data."""

    Base.metadata.create_all(bind=engine)
    apply_phase_two_migrations(engine)
    with SessionLocal() as session:
        seed_phase_two(session, settings.seed_password, settings.reset_seed_passwords)
    yield


app = FastAPI(
    title="AdversaryForge API",
    version="0.3.0",
    description="Secure baseline API with explicit, lab-only Phase 3 scenarios.",
    lifespan=lifespan,
)
configure_logging()

NEWS = [
    NewsItem(id=1, title="Ferrow Dynamics expands resilient automation research", date="2026-08-18", category="Research", summary="New engineering initiatives focus on dependable industrial systems."),
    NewsItem(id=2, title="Operations team recognizes safety milestone", date="2026-07-29", category="Operations", summary="Cross-functional teams completed a successful safety modernization program."),
    NewsItem(id=3, title="Ferrow launches graduate engineering pathway", date="2026-06-12", category="Careers", summary="The program creates practical development opportunities in industrial technology."),
]


@app.middleware("http")
async def log_request(request: Request, call_next):
    """Record only non-sensitive request metadata for future SIEM collection."""

    started_at = perf_counter()
    source_ip = request_source_ip(request) or "unknown"
    try:
        response = await call_next(request)
    except Exception:
        log_event("request_failed", method=request.method, path=request.url.path, source_ip=source_ip, duration_ms=round((perf_counter() - started_at) * 1000, 2))
        raise
    log_event("request_completed", method=request.method, path=request.url.path, source_ip=source_ip, status_code=response.status_code, duration_ms=round((perf_counter() - started_at) * 1000, 2))
    return response


def project_response(project: Project) -> ProjectResponse:
    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        department=project.department.name if project.department else None,
        classification=project.classification,
        status=project.status,
        created_at=project.created_at,
    )


def document_response(document: Document) -> DocumentResponse:
    return DocumentResponse(
        id=document.id,
        title=document.title or document.filename,
        description=document.description,
        classification=document.classification,
        owning_department=document.department.name if document.department else None,
        related_project=document.project.name if document.project else None,
        access_requirements=document.access_requirements,
        created_at=document.created_at,
    )


def employee_response(
    employee: Employee,
    internal: bool = False,
    include_operational_metadata: bool = False,
) -> EmployeeResponse | InternalEmployeeResponse:
    values = {
        "id": employee.id,
        "username": employee.username,
        "first_name": employee.first_name,
        "last_name": employee.last_name,
        "title": employee.title,
        "department": employee.department.name,
    }
    if internal:
        return InternalEmployeeResponse(
            email=employee.email or "",
            office_location=employee.office_location,
            operational_metadata=(
                EMPLOYEE_OPERATIONAL_METADATA.get(employee.username, {"workstream": "corporate services"})
                if include_operational_metadata
                else None
            ),
            **values,
        )
    return EmployeeResponse(**values)


def deny_access(session: Session, user: User, request: Request, resource_type: str, resource_id: int) -> None:
    record_audit_event(
        session,
        "authorization_denied",
        "denied",
        request_source_ip(request),
        actor=user,
        resource_type=resource_type,
        resource_id=str(resource_id),
    )
    session.commit()
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")


@app.get("/health")
def health() -> dict[str, str]:
    return {"service": "adversaryforge-api", "status": "ok"}


@app.get("/api/company", response_model=CompanyResponse)
def get_company() -> CompanyResponse:
    return CompanyResponse(name="Ferrow Dynamics", industry="Industrial automation and engineering technology", summary="A fictional enterprise developing dependable automation, robotics, and infrastructure systems.", headquarters="Manchester, United Kingdom")


@app.get("/api/news", response_model=list[NewsItem])
def get_news() -> list[NewsItem]:
    return NEWS


@app.get("/api/departments", response_model=list[DepartmentResponse])
def get_departments(session: Session = Depends(get_session)) -> list[Department]:
    return list(session.scalars(select(Department).order_by(Department.name)))


@app.get("/api/employees/public", response_model=list[EmployeeResponse])
def get_public_employees(limit: int = Query(default=25, ge=1, le=50), session: Session = Depends(get_session)) -> list[EmployeeResponse]:
    employees = session.scalars(select(Employee).where(Employee.is_public.is_(True)).order_by(Employee.last_name, Employee.first_name).limit(limit))
    return [employee_response(employee) for employee in employees]


@app.get("/api/diagnostics/development")
def development_diagnostics(request: Request, session: Session = Depends(get_session)) -> dict[str, object]:
    """Expose only static lab metadata when CONFIG-001 is explicitly enabled."""

    if not is_enabled("CONFIG-001"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")
    record_audit_event(
        session,
        "scenario_configuration_disclosed",
        "simulated",
        request_source_ip(request),
        resource_type="development_diagnostics",
        scenario_id="CONFIG-001",
    )
    session.commit()
    return safe_development_metadata()


@app.post("/api/auth/login", response_model=LoginResponse)
def login(payload: LoginRequest, request: Request, response: Response, session: Session = Depends(get_session)) -> LoginResponse:
    source_ip = request_source_ip(request)
    user = session.scalar(select(User).where(User.username == payload.username))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        verbose_error = is_enabled("WEB-001") and (user is None or user.is_active)
        message = "Invalid username or password"
        if verbose_error:
            message = "Unknown username" if user is None else "Incorrect password"
        record_audit_event(
            session,
            "scenario_verbose_auth_error" if verbose_error else "authentication_failed",
            "denied",
            source_ip,
            detail={"reason": "invalid_credentials"},
            scenario_id="WEB-001" if verbose_error else None,
        )
        session.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=message)

    raw_token = new_session_token()
    expiration = datetime.now(timezone.utc) + timedelta(minutes=settings.session_ttl_minutes)
    session.add(SessionRecord(user_id=user.id, session_hash=hash_session_token(raw_token), expires_at=expiration, source_ip=source_ip))
    record_audit_event(session, "authentication_succeeded", "success", source_ip, actor=user, resource_type="session")
    session.commit()
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.session_ttl_minutes * 60,
        path="/",
    )
    return LoginResponse(message="Authenticated", expires_in_seconds=settings.session_ttl_minutes * 60)


@app.post("/api/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(request: Request, response: Response, user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> Response:
    raw_token = request.cookies.get(SESSION_COOKIE_NAME)
    active_session = session.scalar(select(SessionRecord).where(SessionRecord.session_hash == hash_session_token(raw_token or ""), SessionRecord.user_id == user.id))
    if active_session:
        active_session.revoked_at = datetime.now(timezone.utc)
    record_audit_event(session, "logout", "success", request_source_ip(request), actor=user, resource_type="session")
    session.commit()
    response.delete_cookie(SESSION_COOKIE_NAME, path="/")
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@app.get("/api/me", response_model=MeResponse)
def get_me(user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> MeResponse:
    if user.employee is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employee profile unavailable")
    employee = user.employee
    return MeResponse(
        profile=ProfileResponse(id=user.id, username=user.username, name=f"{employee.first_name} {employee.last_name}", title=employee.title, department=employee.department.name, role=user.role.name, email=employee.email or "", office_location=employee.office_location),
        projects=[project_response(project) for project in authorized_projects(session, user)],
        documents=[document_response(document) for document in authorized_documents(session, user)],
        announcements=NEWS,
    )


@app.get("/api/employees", response_model=list[InternalEmployeeResponse], response_model_exclude_none=True)
def get_employees(request: Request, user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> list[InternalEmployeeResponse]:
    scenario_enabled = is_enabled("API-002")
    employees = [
        employee_response(employee, internal=True, include_operational_metadata=scenario_enabled)
        for employee in session.scalars(select(Employee).order_by(Employee.last_name, Employee.first_name))
    ]
    if scenario_enabled:
        record_audit_event(
            session,
            "scenario_data_exposure",
            "simulated",
            request_source_ip(request),
            actor=user,
            resource_type="employee_directory",
            scenario_id="API-002",
        )
        session.commit()
    return employees


@app.get("/api/employees/{employee_id}", response_model=InternalEmployeeResponse)
def get_employee(employee_id: int, user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> InternalEmployeeResponse:
    _ = user
    employee = session.get(Employee, employee_id)
    if employee is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return employee_response(employee, internal=True)


@app.get("/api/projects", response_model=list[ProjectResponse])
def get_projects(user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> list[ProjectResponse]:
    return [project_response(project) for project in authorized_projects(session, user)]


@app.get("/api/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, request: Request, user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> ProjectResponse:
    project = session.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    if not can_access_project(session, user, project):
        deny_access(session, user, request, "project", project_id)
    record_audit_event(session, "project_access", "success", request_source_ip(request), actor=user, resource_type="project", resource_id=str(project_id))
    session.commit()
    return project_response(project)


@app.get("/api/documents", response_model=list[DocumentResponse])
def get_documents(user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> list[DocumentResponse]:
    return [document_response(document) for document in authorized_documents(session, user)]


@app.get("/api/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, request: Request, user: User = Depends(get_current_user), session: Session = Depends(get_session)) -> DocumentResponse:
    document = session.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    if not can_access_document(session, user, document):
        if is_enabled("API-001"):
            record_audit_event(
                session,
                "scenario_access_granted",
                "simulated",
                request_source_ip(request),
                actor=user,
                resource_type="document",
                resource_id=str(document_id),
                scenario_id="API-001",
            )
            session.commit()
            return document_response(document)
        deny_access(session, user, request, "document", document_id)
    record_audit_event(session, "document_access", "success", request_source_ip(request), actor=user, resource_type="document", resource_id=str(document_id))
    session.commit()
    return document_response(document)


@app.get("/api/admin/audit-logs", response_model=list[AuditLogResponse])
def get_audit_logs(user: User = Depends(require_roles("administrator")), session: Session = Depends(get_session)) -> list[AuditLogResponse]:
    _ = user
    logs = session.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100))
    return [AuditLogResponse(id=event.id, event_type=event.event_type, actor=event.actor, resource_type=event.resource_type, resource_id=event.resource_id, result=event.result, created_at=event.created_at) for event in logs]


@app.get("/api/admin/scenarios", response_model=list[ScenarioStatusResponse])
def get_scenario_status(user: User = Depends(require_roles("administrator"))) -> list[dict[str, object]]:
    """Allow only administrators to inspect lab scenario configuration and metadata."""

    _ = user
    return status_records()
