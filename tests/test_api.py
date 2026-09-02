"""Safe unit checks for the public Phase 1 API."""

from fastapi.testclient import TestClient
from sqlalchemy import text

from app.config import build_database_url
from app.database import SessionLocal
from app.main import app


def test_health_response_matches_contract() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"service": "adversaryforge-api", "status": "ok"}


def test_database_url_follows_discrete_local_settings(monkeypatch) -> None:
    monkeypatch.delenv("AF_DATABASE_URL", raising=False)
    monkeypatch.setenv("AF_POSTGRES_USER", "phase1_user")
    monkeypatch.setenv("AF_POSTGRES_PASSWORD", "safe local password")
    monkeypatch.setenv("AF_POSTGRES_DB", "phase1_db")
    monkeypatch.setenv("AF_DATABASE_HOST", "phase1-db")
    monkeypatch.setenv("AF_DATABASE_PORT", "5544")

    assert build_database_url() == (
        "postgresql+psycopg://phase1_user:safe+local+password@phase1-db:5544/phase1_db"
    )


def test_database_connection_and_seed_data() -> None:
    with TestClient(app):
        with SessionLocal() as session:
            assert session.execute(text("SELECT 1")).scalar_one() == 1
            assert session.execute(text("SELECT COUNT(*) FROM employees")).scalar_one() == 25


def test_public_routes_return_limited_synthetic_data() -> None:
    with TestClient(app) as client:
        company = client.get("/api/company")
        news = client.get("/api/news")
        departments = client.get("/api/departments")
        employees = client.get("/api/employees/public")

    assert company.status_code == 200
    assert company.json()["name"] == "Ferrow Dynamics"
    assert len(news.json()) == 3
    assert len(departments.json()) == 7
    assert len(employees.json()) == 25
    assert set(employees.json()[0]) == {"id", "username", "first_name", "last_name", "title", "department"}
