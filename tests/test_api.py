"""Safe Phase 1/2 API checks for the isolated Ferrow Dynamics lab."""

import os

from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.config import build_database_url
from app.database import SessionLocal
from app.main import app
from app.models import AuditLog, Document, Project
from app.scenarios import SCENARIOS, status_records


def login(client: TestClient, username: str = "linda.chen") -> None:
    response = client.post(
        "/api/auth/login",
        json={"username": username, "password": os.environ["AF_SEED_PASSWORD"]},
    )
    assert response.status_code == 200
    assert "af_session" in response.cookies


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


def test_login_and_authenticated_identity() -> None:
    with TestClient(app) as client:
        login(client)
        response = client.get("/api/me")

    assert response.status_code == 200
    assert response.json()["profile"]["username"] == "linda.chen"
    assert response.json()["projects"]


def test_failed_login_is_rejected_without_exposing_password_data() -> None:
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "linda.chen", "password": "not-the-right-password"})

    assert response.status_code == 401
    assert os.environ["AF_SEED_PASSWORD"] not in response.text
    assert "password_hash" not in response.text


def test_protected_routes_require_authentication() -> None:
    with TestClient(app) as client:
        response = client.get("/api/me")

    assert response.status_code == 401


def test_authenticated_employee_directory_is_available() -> None:
    with TestClient(app) as client:
        login(client)
        response = client.get("/api/employees")

    assert response.status_code == 200
    assert len(response.json()) == 25
    assert {"email", "office_location"}.issubset(response.json()[0])


def test_project_and_document_authorization_is_server_side() -> None:
    with TestClient(app) as client:
        login(client)
        projects = client.get("/api/projects").json()
        aurora = next(project for project in projects if project["name"] == "Project Aurora")
        assert client.get(f"/api/projects/{aurora['id']}").status_code == 200

        with SessionLocal() as session:
            helios = session.scalar(select(Project).where(Project.name == "Helios Automation"))
            it_document = session.scalar(select(Document).where(Document.filename == "it-security-guidelines.pdf"))
            assert helios is not None
            assert it_document is not None

        assert client.get(f"/api/projects/{helios.id}").status_code == 403
        assert client.get(f"/api/documents/{it_document.id}").status_code == 403


def test_role_denial_and_audit_events_are_recorded() -> None:
    with TestClient(app) as client:
        login(client)
        assert client.get("/api/admin/audit-logs").status_code == 403
        documents = client.get("/api/documents").json()
        handbook = next(document for document in documents if document["title"] == "Employee Handbook")
        assert client.get(f"/api/documents/{handbook['id']}").status_code == 200

    with SessionLocal() as session:
        audit_events = set(session.scalars(select(AuditLog.event_type)))

    assert {"authentication_succeeded", "authorization_denied", "document_access"}.issubset(audit_events)


def test_logout_revokes_the_server_side_session() -> None:
    with TestClient(app) as client:
        login(client)
        assert client.post("/api/auth/logout").status_code == 204
        assert client.get("/api/me").status_code == 401


def test_scenarios_default_to_the_secure_baseline(monkeypatch) -> None:
    for scenario in SCENARIOS:
        monkeypatch.delenv(scenario.environment_flag, raising=False)

    assert not any(record["enabled"] for record in status_records())
    with TestClient(app) as client:
        assert client.get("/api/diagnostics/development").status_code == 404
        login(client)
        directory = client.get("/api/employees")
        assert directory.status_code == 200
        assert "operational_metadata" not in directory.json()[0]


def test_api_001_is_scoped_to_document_detail_and_audited(monkeypatch) -> None:
    monkeypatch.setenv("AF_SCENARIO_API_001", "true")
    with TestClient(app) as client:
        login(client)
        with SessionLocal() as session:
            it_document = session.scalar(select(Document).where(Document.filename == "it-security-guidelines.pdf"))
            helios = session.scalar(select(Project).where(Project.name == "Helios Automation"))
            assert it_document is not None
            assert helios is not None
        response = client.get(f"/api/documents/{it_document.id}")
        assert response.status_code == 200
        assert response.json()["title"] == "IT Security Guidelines"
        # The project authorization path remains secure while API-001 is enabled.
        assert client.get(f"/api/projects/{helios.id}").status_code == 403

    with SessionLocal() as session:
        details = [event.detail for event in session.scalars(select(AuditLog))]
    assert any("API-001" in detail for detail in details)


def test_api_002_only_adds_synthetic_operational_metadata(monkeypatch) -> None:
    monkeypatch.setenv("AF_SCENARIO_API_002", "true")
    with TestClient(app) as client:
        login(client)
        response = client.get("/api/employees")

    assert response.status_code == 200
    exposed = response.json()[0]
    assert "operational_metadata" in exposed
    assert set(exposed["operational_metadata"]).issubset({"workstream", "support_rotation"})
    assert not {"password", "password_hash", "session_hash", "token"}.intersection(exposed)


def test_config_001_only_returns_lab_safe_static_metadata(monkeypatch) -> None:
    monkeypatch.setenv("AF_SCENARIO_CONFIG_001", "true")
    with TestClient(app) as client:
        response = client.get("/api/diagnostics/development")

    assert response.status_code == 200
    assert response.json()["contains_secrets"] is False
    assert response.json()["deployment_profile"] == "ferrow-training-development"
    assert "password" not in response.text.lower()


def test_web_001_only_changes_authentication_error_wording(monkeypatch) -> None:
    with TestClient(app) as client:
        known = client.post("/api/auth/login", json={"username": "linda.chen", "password": "not-the-right-password"})
        unknown = client.post("/api/auth/login", json={"username": "unknown.employee", "password": "not-the-right-password"})
    assert known.json()["detail"] == unknown.json()["detail"] == "Invalid username or password"

    monkeypatch.setenv("AF_SCENARIO_WEB_001", "true")
    with TestClient(app) as client:
        known = client.post("/api/auth/login", json={"username": "linda.chen", "password": "not-the-right-password"})
        unknown = client.post("/api/auth/login", json={"username": "unknown.employee", "password": "not-the-right-password"})
    assert known.json()["detail"] == "Incorrect password"
    assert unknown.json()["detail"] == "Unknown username"


def test_administrator_can_view_scenario_status(monkeypatch) -> None:
    monkeypatch.setenv("AF_SCENARIO_API_002", "true")
    with TestClient(app) as client:
        login(client, username="arthur.hughes")
        response = client.get("/api/admin/scenarios")

    assert response.status_code == 200
    status_by_id = {scenario["scenario_id"]: scenario for scenario in response.json()}
    assert status_by_id["API-002"]["enabled"] is True
    assert status_by_id["API-001"]["enabled"] is False


def test_scenario_status_is_operator_only() -> None:
    with TestClient(app) as client:
        login(client)
        response = client.get("/api/admin/scenarios")

    assert response.status_code == 403
