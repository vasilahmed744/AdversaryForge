"""Public FastAPI surface for the AdversaryForge Phase 1 platform."""

from contextlib import asynccontextmanager
from time import perf_counter

from fastapi import Depends, FastAPI, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine, get_session
from app.logging import configure_logging, log_event
from app.models import Department, Employee
from app.schemas import CompanyResponse, DepartmentResponse, EmployeeResponse, NewsItem
from app.seed import seed_phase_one


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create the Phase 1 schema and seed synthetic data at service startup."""

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_phase_one(session)
    yield


app = FastAPI(
    title="AdversaryForge API",
    version="0.1.0",
    description="Public Phase 1 API for the fictional Ferrow Dynamics portal.",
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
    """Record request metadata without logging query strings, headers, or bodies."""

    started_at = perf_counter()
    source_ip = request.client.host if request.client else "unknown"
    try:
        response = await call_next(request)
    except Exception:
        log_event(
            "request_failed",
            method=request.method,
            path=request.url.path,
            source_ip=source_ip,
            duration_ms=round((perf_counter() - started_at) * 1000, 2),
        )
        raise

    log_event(
        "request_completed",
        method=request.method,
        path=request.url.path,
        source_ip=source_ip,
        status_code=response.status_code,
        duration_ms=round((perf_counter() - started_at) * 1000, 2),
    )
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Return the required non-sensitive API readiness response."""

    return {"service": "adversaryforge-api", "status": "ok"}


@app.get("/api/company", response_model=CompanyResponse)
def get_company() -> CompanyResponse:
    return CompanyResponse(
        name="Ferrow Dynamics",
        industry="Industrial automation and engineering technology",
        summary="A fictional enterprise developing dependable automation, robotics, and infrastructure systems.",
        headquarters="Manchester, United Kingdom",
    )


@app.get("/api/news", response_model=list[NewsItem])
def get_news() -> list[NewsItem]:
    return NEWS


@app.get("/api/departments", response_model=list[DepartmentResponse])
def get_departments(session: Session = Depends(get_session)) -> list[Department]:
    return list(session.scalars(select(Department).order_by(Department.name)))


@app.get("/api/employees/public", response_model=list[EmployeeResponse])
def get_public_employees(
    limit: int = Query(default=25, ge=1, le=50),
    session: Session = Depends(get_session),
) -> list[EmployeeResponse]:
    """Return only the deliberately public employee-directory fields."""

    employees = session.execute(
        select(Employee, Department.name)
        .join(Department, Employee.department_id == Department.id)
        .where(Employee.is_public.is_(True))
        .order_by(Employee.last_name, Employee.first_name)
        .limit(limit)
    )
    return [
        EmployeeResponse(
            id=employee.id,
            username=employee.username,
            first_name=employee.first_name,
            last_name=employee.last_name,
            title=employee.title,
            department=department_name,
        )
        for employee, department_name in employees
    ]
