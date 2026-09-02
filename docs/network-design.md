# Network design

The target architecture separates a red-team zone, a DMZ, and `AF-INTERNAL`. Phase 1 implements only the Docker representation of the public application boundary and database isolation; it does **not** claim to emulate the future IP-addressed lab or an Active Directory environment.

| Source | Destination | Allowed Phase 1 traffic | Rationale |
| --- | --- | --- | --- |
| Local host | `af-nginx` | TCP `8080` to container TCP `80` | Access the public portal and public API |
| `af-nginx` | `af-web` | TCP `80` | Serve static corporate content |
| `af-nginx` | `af-api` | TCP `8000` | Proxy `/health` and `/api/*` |
| `af-api` | `af-db` | TCP `5432` | Required application database access |
| Local host / `af-nginx` | `af-db` | None | Database is never published or attached to the DMZ network |

Future systems will use the documented ranges `AF-DMZ` (`10.10.10.0/24`) and `AF-INTERNAL` (`10.10.20.0/24`) with an explicit firewall boundary. Their provisioning is out of scope for Phase 1. No route or test in this repository targets an arbitrary external address or domain.
