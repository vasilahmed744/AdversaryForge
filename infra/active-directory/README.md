# Ferrow Active Directory foundation

This directory contains declarative, synthetic identity data and deployment inputs for the Phase 5 `ferrow.local` foundation. It does not contain passwords, hashes, credential exports, virtual machines, or Active Directory database files.

| File | Purpose |
| --- | --- |
| `users.csv` | 25 fictional application-aligned domain identities |
| `groups.csv` and `group-memberships.csv` | Least-privilege security-group design and intended membership |
| `service-accounts.csv` | Service-account ownership, lifecycle, and telemetry expectations |
| `computers.csv` | Expected internal host records |
| `ous.md` | OU design and rationale |
| `identity-model.md` | Application-to-AD mapping and administration tiers |
| `gpo-plan.md` | Baseline policy plan; not evidence of applied GPOs |

Run the guarded provisioning scripts only from the designated DC01 VM after the `ferrow.local` forest exists. Users and service accounts are deliberately opt-in script actions because an operator must provide bootstrap values securely at deployment time. The scripts never log those values.
