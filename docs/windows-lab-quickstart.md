# Windows lab quickstart

## DC01

1. Create the Windows Server 2025 VM on VMware Host-only networking, set hostname `DC01`, static `192.168.210.133/24`, DNS `192.168.210.133`, and no default gateway.
2. Copy this repository to the VM, open elevated PowerShell at its root, and run:

```powershell
.\infra\windows\dc01\deploy-dc01.ps1 -RestartAfterPromotion
```

Enter the DSRM value only at the secure prompt. After reboot, sign in as `FERROW\Administrator` and run:

```powershell
.\infra\windows\dc01\complete-dc01.ps1
```

Enter the two bootstrap values only at secure prompts. The script creates the directory objects, applies the supported baseline GPO settings, and prints PASS/FAIL.

## WS01

After DC01 completes, create a Windows 11 VM on the same Host-only network. Assign any unused static `192.168.210.x/24` address, set hostname `WS01`, and copy the repository. Run elevated:

```powershell
.\infra\windows\ws01\deploy-ws01.ps1
Restart-Computer
```

After reboot run:

```powershell
.\infra\windows\ws01\validate-all.ps1
```

## Troubleshooting

| Symptom | Check | Safe remediation |
| --- | --- | --- |
| Promotion preflight fails | `Get-NetIPAddress`, `Get-DnsClientServerAddress`, `Get-NetRoute -DestinationPrefix 0.0.0.0/0` | Use the profile address/prefix/self-DNS and remove the gateway from the Host-only adapter. |
| DC DNS does not resolve | `Resolve-DnsName dc01.ferrow.local -Server 192.168.210.133` | Run `configure-dns.ps1` after promotion; confirm DNS service is running. |
| Forest already exists | `Get-ADDomain` | Do not rerun promotion against an existing/non-DC host; use `validate-all.ps1`. |
| WS01 join fails | `Resolve-DnsName dc01.ferrow.local -Server 192.168.210.133` | Confirm both VMs use the same VMware Host-only network and WS01 DNS is DC01. |
| Secure channel fails | `Test-ComputerSecureChannel` | Confirm time is synchronized and repair only after confirming DNS/DC reachability. |
| Scripts blocked | `Get-ExecutionPolicy -List` | Use a signed/approved local policy or `Set-ExecutionPolicy RemoteSigned -Scope Process`; do not bypass machine policy. |
