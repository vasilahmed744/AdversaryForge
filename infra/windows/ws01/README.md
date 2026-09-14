# WS01

WS01 is the intended Windows 11 Enterprise (or equivalent lab) employee workstation at `10.10.20.20` on `AF-INTERNAL`. It must use DC01 (`10.10.20.10`) as DNS after joining `ferrow.local`.

After setting the hostname to `WS01`, configuring its static address, and confirming DC01 is available, run from an elevated local PowerShell session:

```powershell
.\join-domain.ps1
# The command reboots WS01 after a successful join.
.\validate-workstation.ps1
```

The join script validates its exact hostname/IP, configures the intended DNS server, validates DC resolution and reachability, then opens the standard credential prompt. No domain credential is stored in this repository or passed on a command line.
