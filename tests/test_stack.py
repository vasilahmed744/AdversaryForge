"""Optional Docker-stack checks. They only access Compose service names."""

import os
from urllib.request import urlopen

import pytest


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
