# Network design

Phase 4 implements a segmented Docker integration model for Ferrow Dynamics. It is intentionally limited to DMZ01 and LIN01; DC01, WS01, Active Directory, and SIEM01 are not deployed.

```mermaid
flowchart LR
    K[KALI01 / authorized assessment host] -->|HTTP :8080| N[af-nginx / DMZ01<br/>10.10.10.10]
    subgraph DMZ[AF-DMZ · 10.10.10.0/24]
      N --> W[af-web<br/>10.10.10.11]
      N --> A[af-api / application connector<br/>10.10.10.12]
    end
    A -->|TCP 8081 catalogue only| L
    subgraph INTERNAL[AF-INTERNAL · 10.10.20.0/24 · internal]
      L[af-lin01 / LIN01<br/>10.10.20.30]
    end
    A -->|TCP 5432| D
    subgraph DATA[AF-DATA · 10.10.30.0/24 · internal]
      D[af-db / PostgreSQL]
    end
```

| Network | Purpose | Members | Host-published services |
| --- | --- | --- | --- |
| `AF-DMZ` / `af-dmz` | External-facing application zone | Nginx, web, API | Nginx TCP `8080` only |
| `AF-INTERNAL` / `af-internal` | Internal engineering zone | API application connector, LIN01 | None |
| `AF-DATA` / `af-data` | Database isolation plane | API, PostgreSQL | None |

`af-api` is deliberately dual-homed. It is the documented constrained application connector, not a general purpose jump host: it is the only Phase 4 member spanning DMZ and internal service networks, and LIN01 is the only current internal peer. Docker bridge networking does not provide a stateful per-port firewall between two peers on the same network; the enforced controls at this stage are membership, no host port, no Nginx route, and a minimal single-service internal network. A VM deployment should implement the same policy with host/network firewall rules.

The Compose service names are integration-model names. DMZ01 and LIN01 are the intended Ubuntu Server deployment roles, not a claim that the container representation is a complete host simulation.
