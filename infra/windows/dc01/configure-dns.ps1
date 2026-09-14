[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Import-Module DnsServer

$profile = Import-AfRuntimeProfile -Path $RuntimeProfilePath
Test-AfAdministrator
Assert-AfHostname -ExpectedHostname $profile.DC01.Hostname
Assert-AfDomain -ExpectedDomain $profile.DomainName
Assert-AfIPv4Configuration -ExpectedIPv4 $profile.DC01.IPv4Address -ExpectedPrefixLength $profile.DC01.PrefixLength -ExpectedDnsServer $profile.DC01.DnsServer -ExpectedGateway $profile.DC01.DefaultGateway

$record = Get-DnsServerResourceRecord -ZoneName $profile.DomainName -Name 'dc01' -RRType A -ErrorAction SilentlyContinue
if (-not $record) {
    Add-DnsServerResourceRecordA -ZoneName $profile.DomainName -Name 'dc01' -IPv4Address $profile.DC01.IPv4Address -TimeToLive 01:00:00
}
Write-AfProvisioningEvent -Event 'dns_dc01_record_configured' -Result 'success' -Fields @{ zone = $profile.DomainName; address = $profile.DC01.IPv4Address }
