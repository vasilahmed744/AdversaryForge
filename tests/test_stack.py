"""Optional Docker-stack checks. They only access Compose service names."""

import os
from pathlib import Path
from urllib.request import urlopen

import pytest
from urllib.error import HTTPError


pytestmark = pytest.mark.skipif(
    os.getenv("AF_RUN_STACK_TESTS") != "true",
    reason="Requires the local AdversaryForge Docker Compose stack.",
)


def test_reverse_proxy_serves_website() -> None:
    with urlopen("http://nginx/", timeout=5) as response:
        body = response.read().decode("utf-8")

    assert response.status == 200
    assert "Ferrow Dynamics" in body


def test_docker_health_endpoint_is_available() -> None:
    with urlopen("http://nginx/health", timeout=5) as response:
        body = response.read().decode("utf-8")

    assert response.status == 200
    assert body == '{"service":"adversaryforge-api","status":"ok"}'


def test_internal_engineering_service_is_reachable_only_from_permitted_network() -> None:
    """The API connector is dual-homed; LIN01 is never exposed through Nginx."""

    with urlopen("http://lin01:8081/health", timeout=5) as response:
        health = response.read().decode("utf-8")
    with urlopen("http://lin01:8081/v1/catalogue", timeout=5) as response:
        catalogue = response.read().decode("utf-8")

    assert response.status == 200
    assert '"host":"LIN01"' in health
    assert '"asset_available":true' in catalogue
    assert '"download_available":false' in catalogue


def test_public_reverse_proxy_has_no_internal_engineering_route() -> None:
    with pytest.raises(HTTPError) as error:
        urlopen("http://nginx/engineering-internal/health", timeout=5)

    assert error.value.code == 404


def test_compose_configuration_keeps_lin01_internal_and_unpublished() -> None:
    compose_path = Path("/compose/docker-compose.yml")
    compose = compose_path.read_text(encoding="utf-8")
    lin01_section = compose.split("  lin01:\n", maxsplit=1)[1].split("\n  db:\n", maxsplit=1)[0]

    assert "af_internal:" in compose
    assert "subnet: 10.10.20.0/24" in compose
    assert "internal: true" in compose
    assert "ipv4_address: 10.10.20.30" in lin01_section
    assert "ports:" not in lin01_section
