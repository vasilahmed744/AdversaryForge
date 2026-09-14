# Identity and administrative model

## Application and directory mapping

Phase 2 application authentication remains local and secure; Phase 5 does not wire it to LDAP or AD. The CSV design aligns usernames and departments so a later approved SSO/identity integration can be evaluated without duplicating people.

| Application role | AD account type | Department group | Privileged entitlement |
| --- | --- | --- | --- |
| `employee` / `engineer` | Normal domain user | Relevant `GG-<Department>` | `GG-Engineering-Aurora` only for authorized Aurora staff |
| `manager` | Normal domain user | Relevant department group | Resource approvals, not directory administration |
| `finance` / `hr` | Normal domain user | `GG-Finance` / `GG-HR` | Department resources only |
| `it_admin` | Separate day-to-day user plus future privileged admin identity | `GG-IT-Support` | Delegated support scope only |
| `administrator` | Separate privileged identity when needed | `GG-Application-Admins` | Application scope; not automatically Domain Admin |

## Administrative tiering

1. **Tier 0 — domain administration:** dedicated, minimal domain-admin identities for DC01 operations only. They are not represented as ordinary employee accounts and are never used for web browsing or routine work.
2. **Tier 1 — server administration:** separately assigned server-operator identities for approved server management; no automatic Domain Admin membership.
3. **Tier 2 — workstation support:** `GG-IT-Support` provides delegated support only. Use Windows LAPS for unique local admin credentials when deployed.
4. **Standard user:** normal employee accounts access only department/project resources.

## Project Aurora

The target authorization model is `Project Aurora → GG-Engineering-Aurora → approved engineers`. The group has only the six synthetic Aurora members recorded in `group-memberships.csv`. It does not yet grant Linux file access, SMB access, or any attack-path capability.

## Service accounts

Service accounts are separate from human identities. Interactive logon is disallowed by policy, privileges are limited to the owning host/service, and passwords are never stored in the CSV. Prefer gMSA for compatible Windows services; where it cannot be used, use an operator-supplied, vaulted, rotated deployment secret.
