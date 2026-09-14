# Phase 5 — Active Directory foundation

Phase 5 provides secure, reproducible Active Directory deployment automation and design for Ferrow Dynamics. It does not deploy a Windows VM from Docker, create Active Directory vulnerabilities, connect the application to AD, deploy SIEM01, or implement an attack path.

## Deployment model

| Layer | Implementation | Status |
| --- | --- | --- |
| Application integration | Existing Docker Compose services | Running local integration model |
| Directory infrastructure | Dedicated Windows Server VM (DC01) and Windows 11 VM (WS01) | Operator-provisioned lab VMs |
| Domain | `ferrow.local` / NetBIOS `FERROW` | Created by guarded DC01 script when run by operator |

Do not use a container as an Active Directory substitute. Do not commit VM images, snapshots, virtual disks, unattended XML with secrets, NTDS files, registry exports, tickets, or credentials.

## Hosts and addressing

| Host | Address | Role | DNS |
| --- | --- | --- | --- |
| DC01 | `10.10.20.10` | Windows Server 2022 AD DS and DNS | Self after promotion |
| WS01 | `10.10.20.20` | Windows 11 domain-joined employee workstation | DC01 (`10.10.20.10`) |
| LIN01 | `10.10.20.30` | Existing internal Linux engineering service | DC01 for the full VM lab; container model remains separate |

All Windows infrastructure belongs only on `AF-INTERNAL`. No LDAP/LDAPS, Kerberos, SMB, RPC, RDP, WinRM, or DNS service is published through the DMZ/host edge.

## DC01 procedure

1. Create an isolated Windows Server 2022 VM connected only to the internal lab network.
2. Set hostname `DC01`, static address `10.10.20.10`, and validate local administrator access.
3. Copy the repository to the VM or use an approved local checkout.
4. Run `infra/windows/dc01/install-ad.ps1` elevated. The script validates hostname/address and prompts for the DSRM value without storing it.
5. Reconnect after promotion/reboot, then run `configure-dns.ps1`, `provision-directory.ps1`, and `validate-dc.ps1`.
6. Create users and service accounts only with explicit switches and secure runtime input; ensure affected users change bootstrap credentials at first logon.

## WS01 procedure

1. Create an isolated Windows 11 Enterprise/equivalent VM on the internal lab network.
2. Set hostname `WS01`, static address `10.10.20.20`, and ensure DC01 is available.
3. Run `infra/windows/ws01/join-domain.ps1` elevated. It configures DC01 DNS, validates DC DNS/connectivity, prompts using the native credential dialog, joins, and reboots.
4. After reboot run `validate-workstation.ps1` to check domain membership, secure channel, and DC DNS.

## Directory and authorization model

The 25 user rows mirror Phase 2 usernames/departments. Department groups use `GG-` naming; `GG-Engineering-Aurora` is the future Project Aurora authorization boundary. Application sessions remain local in Phase 5—there is no LDAP/SSO integration and no automatic relationship between application roles and AD privilege.

See [identity architecture](identity-architecture.md), [AD inputs](../infra/active-directory/README.md), and [the GPO plan](../infra/active-directory/gpo-plan.md).

## Runtime validation after VM deployment

```powershell
# DC01
.\infra\windows\dc01\validate-dc.ps1
.\infra\windows\powershell\validation\validate-directory.ps1

# WS01
.\infra\windows\ws01\validate-workstation.ps1
```

Expected validation: `ferrow.local` exists, AD DS/DNS services run, expected DNS records resolve, OUs/groups exist, WS01 is joined, and its secure channel succeeds. These commands were documented and syntax-checked in Phase 5, but they were not run against Windows VMs in this workspace.
