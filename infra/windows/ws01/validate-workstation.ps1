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
    dns_dc01 = (Resolve-DnsName "dc01.$DomainName" -Type A -ErrorAction Stop).IPAddress -contains '10.10.20.10'
}
$result | ConvertTo-Json
