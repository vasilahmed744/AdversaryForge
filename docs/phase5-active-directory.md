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
| DC01 conceptual design | `10.10.20.10` | Windows Server AD DS and DNS | Self after promotion |
| DC01 current VMware runtime | `192.168.210.133/24` | Windows Server 2025 AD DS and DNS | Self (`192.168.210.133`), no gateway |
| WS01 conceptual design | `10.10.20.20` | Windows 11 domain-joined employee workstation | DC01 (`10.10.20.10`) |
| LIN01 | `10.10.20.30` | Existing internal Linux engineering service | DC01 for the full VM lab; container model remains separate |

`10.10.20.0/24` remains the conceptual enterprise `AF-INTERNAL` design. The active VMware host-only runtime is `192.168.210.0/24`; its values are intentionally isolated in `infra/windows/dc01/vmware-runtime.psd1` and can be replaced locally for another lab. No LDAP/LDAPS, Kerberos, SMB, RPC, RDP, WinRM, or DNS service is published through the DMZ/host edge.

## DC01 procedure

1. Use the isolated VMware host-only Windows Server 2025 VM with hostname `DC01`.
2. Configure static `192.168.210.133/24`, no gateway, and DNS `192.168.210.133`.
3. Copy the repository to the VM or use an approved local checkout and open elevated PowerShell at its root.
4. Run the preflight commands below, then `install-ad.ps1`. The script validates hostname, address/prefix, self-DNS, no gateway, elevation, and current domain state before promotion.
5. The script prompts for DSRM material at runtime and invokes `Install-ADDSForest` with `ferrow.local`, `FERROW`, and DNS. It does not store or log that value, and requests an operator reboot.
6. Reboot, sign in as `FERROW\Administrator`, then run DC validation, DNS configuration, directory provisioning, and directory validation in that order.

## WS01 procedure

WS01 is intentionally deferred. After DC01 validation succeeds, choose an unused `192.168.210.0/24` host-only address for WS01, configure DNS to `192.168.210.133`, then join `ferrow.local` using the existing guarded WS01 workflow. Do not configure or deploy WS01 as part of this DC01 alignment task.

## Directory and authorization model

The 25 user rows mirror Phase 2 usernames/departments. Department groups use `GG-` naming; `GG-Engineering-Aurora` is the future Project Aurora authorization boundary. Application sessions remain local in Phase 5—there is no LDAP/SSO integration and no automatic relationship between application roles and AD privilege.

See [identity architecture](identity-architecture.md), [AD inputs](../infra/active-directory/README.md), and [the GPO plan](../infra/active-directory/gpo-plan.md).

## Exact DC01 operator workflow

The recommended minimal workflow is in [Windows lab quickstart](windows-lab-quickstart.md). `deploy-dc01.ps1` performs the guarded promotion stage; `complete-dc01.ps1` performs post-reboot DNS, directory, supported baseline GPO, and validation work.

```powershell
# Run on the DC01 VMware VM from an elevated PowerShell session at the repository root.
hostname
Get-NetIPAddress -AddressFamily IPv4 | Where-Object IPAddress -eq '192.168.210.133'
Get-DnsClientServerAddress -AddressFamily IPv4
Get-NetRoute -DestinationPrefix '0.0.0.0/0'

# Install AD DS/DNS and prepare the new forest. The DSRM value is prompted securely.
.\infra\windows\dc01\install-ad.ps1
Restart-Computer

# After reboot, sign in as FERROW\Administrator and run:
.\infra\windows\dc01\configure-dns.ps1
.\infra\windows\dc01\validate-dc.ps1

# Create OUs and groups, then explicitly create synthetic users/service accounts.
.\infra\windows\dc01\provision-directory.ps1
$initialUserPassword = Read-Host 'Enter temporary synthetic-user bootstrap password' -AsSecureString
$serviceAccountPassword = Read-Host 'Enter service-account bootstrap password' -AsSecureString
.\infra\windows\dc01\provision-directory.ps1 -CreateUsers -CreateServiceAccounts -InitialUserPassword $initialUserPassword -ServiceAccountPassword $serviceAccountPassword
.\infra\windows\powershell\validation\validate-directory.ps1
```

Do not pass secure values on the command line or save them in a file. Use the network commands to validate the pre-promotion state; run `validate-dc.ps1` only after the promotion reboot.

Expected post-promotion validation: `ferrow.local` exists, NetBIOS is `FERROW`, DC01 is a domain controller, AD DS/DNS services run, and `dc01.ferrow.local` resolves through `192.168.210.133`. The Windows commands were syntax-checked in the repository but were not run against the live VM from this workspace.
