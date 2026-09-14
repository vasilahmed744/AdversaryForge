[CmdletBinding()]
param()
Write-Host 'VMware guest deployment is intentionally not automatic without verified VMware Tools and an operator-supplied guest credential.'
Write-Host 'Run check-vmware-automation.ps1. If guest operations are unavailable, build-dc01-package.ps1 and use a VMware Shared Folder.'
