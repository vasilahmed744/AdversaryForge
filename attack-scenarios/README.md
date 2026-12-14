# Attack scenarios

Phase 6 implements one authorized, gated attack path — the vertical
slice (web entry → API-001 BOLA → LIN01 catalogue → Aurora metadata
check) — in `assessment/`. Scenarios remain disabled by default and
are enabled only inside the slice config (`--slice`).

Future scenarios must be approved, non-destructive, lab-bound,
documented, and secure by default. No scenario targets a system
outside the authorized lab scope.
