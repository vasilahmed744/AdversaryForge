"""Phase 6 — asset model, built from the existing Phase 2 seed data.

Assets are synthetic Ferrow Dynamics lab assets only. DC01/WS01 are
``planned`` (Phase 5 automation exists; live AD is NOT proven here) and
are never valid assessment targets in the Phase 6 slice. The Project
Aurora prototype is metadata-only: its file is never downloaded, copied,
or read beyond a short header used to confirm format and size.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Mirrors infra/docker/api/app/seed.py (authoritative seed source).
# Kept as plain data here so the stdlib-only engine never imports FastAPI
# or SQLAlchemy code.
PROJECTS = (
    "Project Aurora",
    "Atlas Robotics",
    "Helios Automation",
    "Sentinel Infrastructure",
    "Nova Control Systems",
)

PROJECT_MEMBERS = {
    "Project Aurora": ("a.rahman", "linda.chen", "maya.patel", "henry.adams", "grace.lee", "mia.scott"),
    "Atlas Robotics": ("sarah.miller", "zoe.martin", "ivy.cooper", "linda.chen"),
    "Helios Automation": ("noah.bennett", "leo.turner", "theo.brooks"),
    "Sentinel Infrastructure": ("daniel.price", "ethan.clarke", "samuel.green", "caleb.ward"),
    "Nova Control Systems": ("a.rahman", "henry.adams", "grace.lee"),
}

# (filename, title, classification, project or None, access rule)
DOCUMENTS = (
    ("employee-handbook.pdf", "Employee Handbook", "internal", None, "Authenticated Ferrow employee"),
    ("engineering-standards.pdf", "Engineering Standards", "internal", None, "Authenticated Ferrow employee"),
    ("project-aurora-overview.pdf", "Project Aurora Overview", "confidential", "Project Aurora",
     "Aurora project membership or Engineering management"),
    ("robotics-architecture-overview.pdf", "Robotics Architecture Overview", "restricted", "Atlas Robotics",
     "Atlas project membership or Research management"),
    ("it-security-guidelines.pdf", "IT Security Guidelines", "restricted", "Sentinel Infrastructure",
     "IT department or IT administration"),
)

EMPLOYEE_COUNT = 25

AURORA_PDF_RELATIVE = Path("infra/docker/lin01/documents/Project_Aurora_Prototype.pdf")
# Only the first bytes of the PDF are ever read (header/version metadata).
AURORA_PDF_HEADER_BYTES = 2048


@dataclass(frozen=True)
class Asset:
    asset_id: str
    name: str
    kind: str  # web | api | linux | windows | document
    host: str
    classification: str
    status: str  # active | planned
    notes: str = ""


def load_assets() -> list[Asset]:
    """Return the synthetic Ferrow Dynamics lab asset inventory."""
    return [
        Asset("ferrow-web", "Ferrow Dynamics corporate portal", "web",
              "af-web (DMZ)", "internal", "active",
              "Public portal behind Nginx; entry point of the Phase 6 slice."),
        Asset("ferrow-api", "Ferrow Dynamics enterprise API", "api",
              "af-api (DMZ)", "internal", "active",
              "Authenticated API; hosts the Phase 3 scenario registry (API-001)."),
        Asset("lin01", "LIN01 internal engineering catalogue", "linux",
              "LIN01 (internal)", "internal", "active",
              "Internal-only catalogue service; metadata only, no downloads."),
        Asset("aurora-document", "Project Aurora Prototype (synthetic)", "document",
              "LIN01", "restricted", "active",
              "Metadata-only check. download_available is false; never downloaded."),
        Asset("dc01", "DC01 domain controller (ferrow.local)", "windows",
              "DC01 (VMware host-only)", "restricted", "planned",
              "Phase 5 automation exists; live promotion NOT proven here. "
              "Not a Phase 6 assessment target."),
        Asset("ws01", "WS01 employee workstation", "windows",
              "WS01 (VMware host-only)", "internal", "planned",
              "Domain join deferred by design. Not a Phase 6 assessment target."),
    ]


def get_asset(asset_id: str) -> Asset | None:
    for asset in load_assets():
        if asset.asset_id == asset_id:
            return asset
    return None


def can_access_document(username: str, filename: str) -> bool:
    """Mirror the Phase 2 authorization rule for one synthetic document.

    Internal documents are readable by any authenticated employee.
    Project documents require project membership (the simplified model
    used by the slice; the full API also grants some management/role
    paths, which the slice deliberately does not rely on).
    """
    for doc_filename, _title, _classification, project, _rule in DOCUMENTS:
        if doc_filename == filename:
            if project is None:
                return True
            return username in PROJECT_MEMBERS.get(project, ())
    return False


def aurora_document_metadata(repo_root: Path) -> dict:
    """Read-only metadata check for the synthetic Project Aurora prototype.

    Reads at most the first ``AURORA_PDF_HEADER_BYTES`` bytes to confirm
    the PDF header/version and the file size. The document content is
    never read, copied, downloaded, or included in evidence.
    """
    pdf_path = Path(repo_root) / AURORA_PDF_RELATIVE
    if not pdf_path.is_file():
        return {
            "title": "Project Aurora Prototype",
            "classification": "restricted",
            "asset_available": False,
            "download_available": False,
            "error": "synthetic asset file not present in this checkout",
        }
    size_bytes = pdf_path.stat().st_size
    header = pdf_path.read_bytes()[:AURORA_PDF_HEADER_BYTES].decode("latin-1", errors="replace")
    version_match = re.search(r"%PDF-(\d+\.\d+)", header)
    page_match = re.search(r"/Count\s+(\d+)", header)
    return {
        "title": "Project Aurora Prototype",
        "classification": "restricted",
        "asset_available": True,
        "download_available": False,
        "size_bytes": size_bytes,
        "pdf_version": version_match.group(1) if version_match else "unknown",
        "page_count": int(page_match.group(1)) if page_match else None,
        "relative_path": str(AURORA_PDF_RELATIVE),
    }
