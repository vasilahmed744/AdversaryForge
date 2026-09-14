[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'), [switch]$NoRestart)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
$profile = Import-AfRuntimeProfile -Path $RuntimeProfilePath
Test-AfAdministrator; Assert-AfHostname -ExpectedHostname $profile.WS01.Hostname
$adapter = Get-NetAdapter | Where-Object Status -eq 'Up' | Select-Object -First 1
if (-not $adapter) { throw 'No active network adapter was found.' }
$address = Get-NetIPAddress -InterfaceIndex $adapter.ifIndex -AddressFamily IPv4 | Where-Object { $_.PrefixOrigin -eq 'Manual' -and $_.PrefixLength -eq $profile.WS01.PrefixLength } | Select-Object -First 1
if (-not $address -or $address.IPAddress -eq $profile.DC01.IPv4Address) { throw 'WS01 requires a unique static IPv4 address on the VMware host-only subnet.' }
Set-DnsClientServerAddress -InterfaceIndex $adapter.ifIndex -ServerAddresses $profile.DC01.DnsServer
if (-not (Resolve-DnsName "dc01.$($profile.DomainName)" -Server $profile.DC01.DnsServer -ErrorAction SilentlyContinue)) { throw 'DC01 DNS resolution failed.' }
$credential = Get-Credential -Message "Enter an authorized $($profile.DomainName) domain-join credential"
Add-Computer -DomainName $profile.DomainName -Server "dc01.$($profile.DomainName)" -Credential $credential -Force
if (-not $NoRestart) { Restart-Computer -Force }
