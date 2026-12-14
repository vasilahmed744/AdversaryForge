"""Phase 6 — authorization / scope enforcement for assessments.

An assessment may only touch targets and scenarios named in an explicit,
time-limited Authorization. Anything else raises :class:`ScopeViolation`
and is logged by the engine. There is no implicit or wildcard scope:
an empty target list authorizes nothing.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


class ScopeViolation(Exception):
    """Raised when an assessment step targets something outside its scope."""


@dataclass(frozen=True)
class Authorization:
    """Explicit, time-limited permission to run an assessment.

    operator: the named operator running the assessment (synthetic lab user).
    allowed_targets: asset ids from ``assessment.assets`` (e.g. "ferrow-web").
    allowed_scenarios: scenario ids from the Phase 3 registry (e.g. "API-001").
    expires_at: UTC datetime after which the authorization is void.
      ``None`` means the authorization never expires — only acceptable for
      the deterministic unit-test fixtures, never for a real run.
    assessment_id: label tying the authorization to one assessment job.
    """

    operator: str
    allowed_targets: tuple[str, ...] = ()
    allowed_scenarios: tuple[str, ...] = ()
    expires_at: datetime | None = None
    assessment_id: str = "unlabelled-assessment"

    def is_expired(self, now: datetime | None = None) -> bool:
        if self.expires_at is None:
            return False
        moment = now or datetime.now(timezone.utc)
        return moment >= self.expires_at

    def check_target(self, target: str, now: datetime | None = None) -> None:
        """Raise ScopeViolation unless ``target`` is in scope and unexpired."""
        if self.is_expired(now):
            raise ScopeViolation(
                f"Authorization '{self.assessment_id}' has expired; "
                "no assessment target is permitted."
            )
        if target not in self.allowed_targets:
            raise ScopeViolation(
                f"Target '{target}' is outside the authorized scope "
                f"of assessment '{self.assessment_id}'."
            )

    def check_scenario(self, scenario_id: str, now: datetime | None = None) -> None:
        """Raise ScopeViolation unless ``scenario_id`` is in scope and unexpired."""
        if self.is_expired(now):
            raise ScopeViolation(
                f"Authorization '{self.assessment_id}' has expired; "
                "no assessment scenario is permitted."
            )
        if scenario_id not in self.allowed_scenarios:
            raise ScopeViolation(
                f"Scenario '{scenario_id}' is outside the authorized scope "
                f"of assessment '{self.assessment_id}'."
            )


def authorize_from_config(config: dict) -> Authorization:
    """Build an Authorization from a plain config dict (slice config file).

    Expected keys: ``operator`` (str), ``allowed_targets`` (list of str),
    ``allowed_scenarios`` (list of str), ``expires_at`` (ISO-8601 string),
    ``assessment_id`` (str). Missing keys fall back to the safe defaults:
    no targets, no scenarios. ``expires_at`` must parse as ISO-8601 or
    a ValueError is raised — an unparseable expiry never silently passes.
    """
    expires_raw = config.get("expires_at")
    expires_at = None
    if expires_raw:
        expires_at = datetime.fromisoformat(str(expires_raw))
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
    return Authorization(
        operator=str(config.get("operator", "assessment-operator")),
        allowed_targets=tuple(config.get("allowed_targets", ())),
        allowed_scenarios=tuple(config.get("allowed_scenarios", ())),
        expires_at=expires_at,
        assessment_id=str(config.get("assessment_id", "unlabelled-assessment")),
    )
