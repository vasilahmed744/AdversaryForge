[CmdletBinding()]
param([string]$DomainName = 'ferrow.local')

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Assert-AfHostname -ExpectedHostname 'WS01'

$computerSystem = Get-CimInstance Win32_ComputerSystem
if (-not $computerSystem.PartOfDomain -or $computerSystem.Domain -ne $DomainName) {
    throw "WS01 is not joined to $DomainName."
}
$result = [ordered]@{
    hostname = $env:COMPUTERNAME
    domain = $computerSystem.Domain
    secure_channel = (Test-ComputerSecureChannel -Verbose:$false)
    dns_dc01 = (Resolve-DnsName "dc01.$DomainName" -Type A -ErrorAction Stop).IPAddress -contains '192.168.210.133'
    # Runtime DC01 address from infra/windows/config/lab-runtime.psd1 (VMware host-only).
    # The 10.10.20.0/24 addresses are the conceptual design only; do not use them here.
}
$result | ConvertTo-Json
