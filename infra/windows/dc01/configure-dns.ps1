[CmdletBinding()]
param([string]$ZoneName = 'ferrow.local')

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Import-Module DnsServer

Test-AfAdministrator
Assert-AfHostname -ExpectedHostname 'DC01'
Assert-AfDomain -ExpectedDomain $ZoneName

$records = @(
    @{ Name = 'dc01'; Address = '10.10.20.10' },
    @{ Name = 'ws01'; Address = '10.10.20.20' },
    @{ Name = 'lin01'; Address = '10.10.20.30' },
    @{ Name = 'engineering-internal'; Address = '10.10.20.30' },
    @{ Name = 'portal'; Address = '10.10.10.10' },
    @{ Name = 'api'; Address = '10.10.10.10' }
)
foreach ($record in $records) {
    $existing = Get-DnsServerResourceRecord -ZoneName $ZoneName -Name $record.Name -RRType A -ErrorAction SilentlyContinue
    if (-not $existing) {
        Add-DnsServerResourceRecordA -ZoneName $ZoneName -Name $record.Name -IPv4Address $record.Address -TimeToLive 01:00:00
    }
}
Write-AfProvisioningEvent -Event 'dns_records_configured' -Result 'success' -Fields @{ zone = $ZoneName; record_count = $records.Count }
