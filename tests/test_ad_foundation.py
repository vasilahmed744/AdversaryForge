"""Repository-only checks for the Phase 5 AD deployment foundation."""

import csv
import re
from pathlib import Path


def repository_root() -> Path:
    """Resolve source mounts in Compose or the checkout for standalone pytest."""

    return Path("/ad") if Path("/ad").is_dir() else Path(__file__).resolve().parents[1] / "infra" / "active-directory"


def load_csv(name: str) -> list[dict[str, str]]:
    with (repository_root() / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def test_ad_users_are_synthetic_complete_and_password_free() -> None:
    users = load_csv("users.csv")

    assert len(users) == 25
    assert len({user["username"] for user in users}) == len(users)
    assert {"a.rahman", "linda.chen", "arthur.hughes"}.issubset({user["username"] for user in users})
    assert all(user["email"].endswith("@ferrow.local") for user in users)
    assert not any("password" in field.lower() or "hash" in field.lower() for field in users[0])


def test_ad_groups_memberships_and_aurora_boundary_are_consistent() -> None:
    users = {user["username"] for user in load_csv("users.csv")}
    groups = {group["group_name"] for group in load_csv("groups.csv")}
    memberships = load_csv("group-memberships.csv")

    assert "GG-Engineering-Aurora" in groups
    assert all(membership["group_name"] in groups for membership in memberships)
    assert all(membership["username"] in users for membership in memberships)
    assert {item["username"] for item in memberships if item["group_name"] == "GG-Engineering-Aurora"} == {
        "a.rahman", "linda.chen", "maya.patel", "henry.adams", "grace.lee", "mia.scott"
    }


def test_service_accounts_and_computers_are_non_secret_deployment_inputs() -> None:
    service_accounts = load_csv("service-accounts.csv")
    computers = load_csv("computers.csv")

    assert {item["sam_account_name"] for item in service_accounts} == {
        "svc_web", "svc_backup", "svc_monitor", "svc_git", "svc_app"
    }
    assert all(item["interactive_logon_allowed"] == "false" for item in service_accounts)
    assert {(item["name"], item["ipv4_address"]) for item in computers} >= {
        ("DC01", "10.10.20.10"), ("WS01", "10.10.20.20"), ("LIN01", "10.10.20.30")
    }


def test_guarded_windows_scripts_and_ad_documents_exist() -> None:
    root = repository_root().parent
    expected = [
        root / "windows/dc01/install-ad.ps1",
        root / "windows/config/lab-runtime.psd1",
        root / "windows/dc01/deploy-dc01.ps1",
        root / "windows/dc01/complete-dc01.ps1",
        root / "windows/dc01/configure-dns.ps1",
        root / "windows/dc01/provision-directory.ps1",
        root / "windows/dc01/validate-dc.ps1",
        root / "windows/ws01/join-domain.ps1",
        root / "windows/ws01/deploy-ws01.ps1",
        root / "windows/ws01/validate-all.ps1",
        root / "windows/ws01/validate-workstation.ps1",
        root / "windows/powershell/common/AdversaryForge.Common.psm1",
        root / "windows/powershell/validation/validate-directory.ps1",
        repository_root() / "identity-model.md",
        repository_root() / "gpo-plan.md",
    ]
    for path in expected:
        assert path.is_file(), path

    install_script = (root / "windows/dc01/install-ad.ps1").read_text(encoding="utf-8")
    join_script = (root / "windows/ws01/join-domain.ps1").read_text(encoding="utf-8")
    assert "Assert-AfHostname -ExpectedHostname $profile.DC01.Hostname" in install_script
    assert "Read-Host" in install_script
    assert "Import-AfRuntimeProfile" in install_script
    assert "Assert-AfIPv4Configuration" in install_script
    assert "Assert-AfHostname -ExpectedHostname $profile.WS01.Hostname" in join_script
    assert "Get-Credential" in join_script


def test_ad_source_does_not_contain_plaintext_password_assignment() -> None:
    root = repository_root().parent
    source_files = list(repository_root().glob("*.csv")) + list((root / "windows").rglob("*.ps1"))
    plaintext_assignment = re.compile(r"(?:password|pwd)\s*=\s*['\"]", re.IGNORECASE)

    for path in source_files:
        content = path.read_text(encoding="utf-8").lower()
        assert not plaintext_assignment.search(content), path
        assert "convertto-securestring -asplaintext" not in content, path


def test_vmware_runtime_profile_is_non_secret_and_matches_dc01_lab() -> None:
    root = repository_root().parent
    profile = (root / "windows/config/lab-runtime.psd1").read_text(encoding="utf-8")

    assert "192.168.210.133" in profile
    assert "PrefixLength = 24" in profile
    assert "DefaultGateway = ''" in profile
    assert "ferrow.local" in profile
    assert "FERROW" in profile
    assert "password" not in profile.lower()


def test_dc01_iso_builder_and_clickable_launcher_exist() -> None:
    builder = Path("/tools/build-dc01-iso.ps1") if Path("/tools").is_dir() else Path(__file__).resolve().parents[1] / "tools/build-dc01-iso.ps1"
    launcher = Path("/BUILD-DC01-ISO.cmd") if Path("/tools").is_dir() else Path(__file__).resolve().parents[1] / "BUILD-DC01-ISO.cmd"
    assert builder.is_file()
    assert launcher.is_file()
    content = builder.read_text(encoding="utf-8")
    assert "AdversaryForge-DC01-Setup.iso" in content
    assert "oscdimg.exe" in content
    assert "Package validation failed" in content
