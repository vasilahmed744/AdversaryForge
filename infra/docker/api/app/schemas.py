"""Request and response contracts for the Ferrow Dynamics API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CompanyResponse(BaseModel):
    name: str
    industry: str
    summary: str
    headquarters: str


class NewsItem(BaseModel):
    id: int
    title: str
    date: str
    category: str
    summary: str


class DepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str


class EmployeeResponse(BaseModel):
    id: int
    username: str
    first_name: str
    last_name: str
    title: str
    department: str = Field(description="Publicly listed department name")


class InternalEmployeeResponse(EmployeeResponse):
    email: str
    office_location: str | None
    operational_metadata: dict[str, str] | None = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str
    department: str | None
    classification: str
    status: str
    created_at: datetime | None


class DocumentResponse(BaseModel):
    id: int
    title: str
    description: str | None
    classification: str
    owning_department: str | None
    related_project: str | None
    access_requirements: str | None
    created_at: datetime | None


class ProfileResponse(BaseModel):
    id: int
    username: str
    name: str
    title: str
    department: str
    role: str
    email: str
    office_location: str | None


class MeResponse(BaseModel):
    profile: ProfileResponse
    projects: list[ProjectResponse]
    documents: list[DocumentResponse]
    announcements: list[NewsItem]


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=12, max_length=256)


class LoginResponse(BaseModel):
    message: str
    expires_in_seconds: int


class AuditLogResponse(BaseModel):
    id: int
    event_type: str
    actor: str | None
    resource_type: str | None
    resource_id: str | None
    result: str
    created_at: datetime | None


class ScenarioStatusResponse(BaseModel):
    scenario_id: str
    name: str
    category: str
    environment_flag: str
    enabled: bool
    description: str
    root_cause: str
    affected_component: str
    impact: str
    remediation: str
    cwe: str
    owasp: str
    telemetry: str
    mitre: str | None
