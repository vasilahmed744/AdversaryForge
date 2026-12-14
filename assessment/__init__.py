"""AdversaryForge assessment package — Phases 6–10 (stdlib only).

Submodules:
  scope              Authorization / scope enforcement
  assets             Synthetic lab asset model (seed-derived)
  paths              Attack-path graph
  evidence           Evidence store (JSON records)
  jobs               Job tracking (id, status, steps, errors, audit)
  engine             Phase 6 integrated attack-path engine
  detections         Phase 7 detection rules + evaluator
  validation         Phase 8 purple-team harness
  reporting          Phase 9 report generator (HTML + Markdown)
  scenario_metadata  Phase 3 scenario registry reuse
"""

__all__ = [
    "scope",
    "assets",
    "paths",
    "evidence",
    "jobs",
    "engine",
    "detections",
    "validation",
    "reporting",
    "scenario_metadata",
]
