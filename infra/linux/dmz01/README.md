# DMZ01

DMZ01 is the logical Ferrow Dynamics public application host. In the Phase 4 integration model it is represented by the `af-nginx`, `af-web`, and `af-api` containers on `AF-DMZ` (`10.10.10.0/24`). `af-nginx` is assigned `10.10.10.10` and is the only service with a host-published port (`8080` by default).

The production-style lab deployment target is Ubuntu Server 22.04/24.04. Docker is a reproducible integration model, not a claim that containers are substitutes for a fully managed Linux host. DMZ01 has no direct connection to PostgreSQL: only the API has the constrained data-plane attachment it needs. Its only Phase 4 internal dependency is the application connector path from `af-api` to LIN01's catalogue service.

See [the Phase 4 guide](../../../docs/phase4-linux-infrastructure.md) and [network access policy](../../../docs/network-access-policy.md) for supported flows and deployment boundaries.
