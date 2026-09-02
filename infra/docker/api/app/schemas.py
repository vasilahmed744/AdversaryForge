"""Response contracts for the public Phase 1 API."""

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
