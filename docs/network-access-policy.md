# Network access policy

This Phase 4 policy covers only the implemented Docker integration model. It is designed to be carried forward to firewall rules in the Ubuntu lab deployment.

| Source | Destination | Service | Policy | Reason |
| --- | --- | --- | --- | --- |
| Authorized host / KALI01 | DMZ01 (`af-nginx`) | HTTP TCP `8080` → `80` | Allowed | Public portal and API entry point |
| `af-nginx` | `af-web` | HTTP TCP `80` | Allowed | Corporate static portal |
| `af-nginx` | `af-api` | HTTP TCP `8000` | Allowed | `/health` and `/api/*` reverse proxy |
| `af-api` | `af-db` | PostgreSQL TCP `5432` | Allowed | Required application persistence |
| `af-api` | LIN01 (`af-lin01`) | HTTP TCP `8081` | Allowed, constrained | Internal engineering catalogue health and metadata |
| External / KALI01 | LIN01 | Any | Denied | LIN01 has no host port or public proxy route |
| `af-nginx` / `af-web` | LIN01 | Any | Denied by network membership | No internal network attachment |
| LIN01 | PostgreSQL | Any | Denied by network membership | Engineering catalogue has no database dependency |
| Any host | PostgreSQL | Any | Denied | PostgreSQL has no host-published port |

The catalogue intentionally does not expose an artifact-download endpoint. Phase 4 prepares a protected synthetic asset at LIN01; it does not create an external-to-internal attack path.

## Management access

Compose administration occurs through local Docker Desktop commands. The intended Ubuntu LIN01 deployment allows administrator SSH only from a separately defined management segment; SSH is not represented or published in the container integration model. No management service is reachable through the public Nginx endpoint.

## Verification

The stack tests make a permitted API-container-to-LIN01 catalogue request and confirm that Nginx returns `404` for an internal engineering path. Compose configuration tests also confirm LIN01 has no `ports` declaration. These expected failures are successful segmentation validations, not application defects.
