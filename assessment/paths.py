"""Phase 6 — attack-path graph: nodes, edges, and prerequisites.

The graph is a model, not an exploit chain. Each node names one safe,
non-destructive, authorized step; an edge means "may run after". A step
only runs when every prerequisite node completed successfully, so a
blocked step stops everything downstream instead of being skipped over.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PathNode:
    node_id: str
    label: str
    kind: str  # entry | api | linux | document
    asset_id: str
    prerequisites: tuple[str, ...] = ()
    description: str = ""


@dataclass(frozen=True)
class PathEdge:
    from_id: str
    to_id: str


SLICE_NODES = (
    PathNode(
        "web_entry",
        "Authorized web entry",
        "entry",
        "ferrow-web",
        (),
        "Authenticate as the authorized synthetic operator on the Ferrow portal.",
    ),
    PathNode(
        "api_bola",
        "API-001 BOLA check (document metadata only)",
        "api",
        "ferrow-api",
        ("web_entry",),
        "Request Project Aurora overview metadata as a user who is not an "
        "Aurora member. Runs only when API-001 is explicitly enabled inside "
        "the slice config; disabled by default everywhere else.",
    ),
    PathNode(
        "lin01_catalogue",
        "LIN01 engineering catalogue (metadata only)",
        "linux",
        "lin01",
        ("api_bola",),
        "Read the internal catalogue listing. Metadata only; no downloads.",
    ),
    PathNode(
        "aurora_metadata",
        "Project Aurora prototype metadata check (read-only)",
        "document",
        "aurora-document",
        ("lin01_catalogue",),
        "Confirm the synthetic prototype's format/size metadata only. "
        "download_available is false; the file is never downloaded.",
    ),
)

SLICE_EDGES = (
    PathEdge("web_entry", "api_bola"),
    PathEdge("api_bola", "lin01_catalogue"),
    PathEdge("lin01_catalogue", "aurora_metadata"),
)


def build_slice_graph() -> tuple[list[PathNode], list[PathEdge]]:
    """Return the Phase 6 vertical-slice attack path (nodes, edges)."""
    return list(SLICE_NODES), list(SLICE_EDGES)


def ordered_nodes(nodes: list[PathNode]) -> list[PathNode]:
    """Topologically order nodes by their prerequisites (slice is linear)."""
    ordered: list[PathNode] = []
    done: set[str] = set()
    remaining = list(nodes)
    while remaining:
        progressed = False
        for node in list(remaining):
            if all(prereq in done for prereq in node.prerequisites):
                ordered.append(node)
                done.add(node.node_id)
                remaining.remove(node)
                progressed = True
        if not progressed:
            missing = ", ".join(node.node_id for node in remaining)
            raise ValueError(f"Attack-path graph has unsatisfiable prerequisites: {missing}")
    return ordered


def missing_prerequisites(node: PathNode, completed: set[str]) -> list[str]:
    """Prerequisites of ``node`` that have not completed successfully."""
    return [prereq for prereq in node.prerequisites if prereq not in completed]
