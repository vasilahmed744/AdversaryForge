# DC01

DC01 is the intended Windows Server 2022 domain controller and DNS server for `ferrow.local` (`FERROW`) at `10.10.20.10`. It belongs only on `AF-INTERNAL`; do not publish LDAP, Kerberos, SMB, RPC, RDP, or WinRM through the DMZ.

On a fresh dedicated lab VM, set hostname `DC01` and its static address before opening an elevated PowerShell session:

```powershell
.\install-ad.ps1
# Reconnect after the required promotion reboot.
.\configure-dns.ps1
.\provision-directory.ps1
# Supply secure values interactively only when users/service accounts are required:
.\provision-directory.ps1 -CreateUsers -InitialUserPassword (Read-Host -AsSecureString)
.\validate-dc.ps1
```

`install-ad.ps1` refuses a non-DC01 hostname, missing administrator context, or unexpected static IP. It prompts for DSRM material at runtime and does not write it to output. `provision-directory.ps1` is idempotent for OUs/groups and only creates users or service accounts when their explicit switches and secure runtime inputs are supplied.
