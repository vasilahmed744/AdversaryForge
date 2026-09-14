# DC01

DC01 is the intended `ferrow.local` (`FERROW`) domain controller and DNS server. The conceptual enterprise design reserves `10.10.20.10`; the current VMware host-only runtime profile uses `192.168.210.133/24`, self-DNS, and no gateway. The runtime profile is non-secret and configurable, while the domain/host guardrails remain mandatory. Do not publish LDAP, Kerberos, SMB, RPC, RDP, or WinRM through the DMZ.

On a fresh dedicated lab VM, set hostname `DC01` and its static address before opening an elevated PowerShell session:

```powershell
.\install-ad.ps1
# Reboot manually, then sign in as FERROW\Administrator.
Restart-Computer
.\configure-dns.ps1
.\validate-dc.ps1
.\provision-directory.ps1
```

`install-ad.ps1` refuses a non-DC01 hostname, missing administrator context, incorrect address/prefix/self-DNS/no-gateway settings, or an unexpected existing domain state. It prompts for DSRM material at runtime and does not write it to output. `provision-directory.ps1` is idempotent for OUs/groups and only creates users or service accounts when their explicit switches and secure runtime inputs are supplied.
