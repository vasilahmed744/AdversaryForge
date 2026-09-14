[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
$profile = Import-AfRuntimeProfile -Path $RuntimeProfilePath
try {
    Assert-AfHostname -ExpectedHostname $profile.WS01.Hostname
    $system = Get-CimInstance Win32_ComputerSystem
    if (-not $system.PartOfDomain -or $system.Domain -ne $profile.DomainName) { throw 'WS01 is not joined to ferrow.local.' }
    if (-not (Test-ComputerSecureChannel)) { throw 'WS01 secure channel failed.' }
    if (-not (Resolve-DnsName "dc01.$($profile.DomainName)" -Server $profile.DC01.DnsServer -ErrorAction SilentlyContinue)) { throw 'DC01 DNS resolution failed.' }
    Write-Host 'PASS: WS01 domain membership, secure channel, and DC01 DNS validated.'
}
catch { Write-Host "FAIL: $($_.Exception.Message)"; exit 1 }
