# WS01

WS01 is the intended Windows 11 Enterprise (or equivalent lab) employee workstation. The conceptual design uses `10.10.20.20`; the current VMware Host-only lab should use any unused static `192.168.210.x/24` address and DC01 (`192.168.210.133`) as DNS after joining `ferrow.local`.

After setting the hostname to `WS01`, configuring its static address, and confirming DC01 is available, run from an elevated local PowerShell session:

```powershell
.\deploy-ws01.ps1
Restart-Computer
.\validate-all.ps1
```

The deployment script validates hostname and a unique manual static IPv4 address, configures the profile DNS server, validates DC resolution, then opens the standard credential prompt. No domain credential is stored in this repository or passed on a command line.
