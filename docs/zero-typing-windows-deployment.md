# Zero-typing VMware deployment

On the host, run `tools\build-dc01-package.ps1`. Share/copy the resulting ZIP to DC01 using VMware Shared Folders, extract it, and double-click `START-DC01-SETUP.cmd`. Approve UAC and enter only the requested DSRM password. After reboot and sign-in, RunOnce opens Finish; if it does not, double-click `FINISH-DC01-SETUP.cmd`. Enter bootstrap passwords only in secure prompts and wait for PASS.

For WS01 later, build the WS01 package, choose a unique static address in the Host-only subnet, extract it, double-click Start, provide the domain credential securely, reboot, then double-click Finish.

VMware Tools/vmrun are optional. Use `tools\check-vmware-automation.ps1`; the supported fallback is a VMware Shared Folder, File Explorer, extract, and double-click—no guest PowerShell typing.
