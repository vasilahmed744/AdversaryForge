[CmdletBinding()]
param(
    [string]$DomainName = 'ferrow.local',
    [string]$DomainController = '10.10.20.10'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force

Test-AfAdministrator
Assert-AfHostname -ExpectedHostname 'WS01'
if (-not (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -eq '10.10.20.20' })) {
    throw 'Refusing domain join: WS01 must first have the expected static address 10.10.20.20.'
}
$adapter = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' } | Select-Object -First 1
if (-not $adapter) { throw 'No active network adapter was found.' }
Set-DnsClientServerAddress -InterfaceIndex $adapter.ifIndex -ServerAddresses $DomainController
if (-not (Resolve-DnsName "dc01.$DomainName" -Server $DomainController -ErrorAction SilentlyContinue)) {
    throw "DNS validation failed for dc01.$DomainName using $DomainController."
}
if (-not (Test-Connection -ComputerName "dc01.$DomainName" -Count 1 -Quiet)) {
    throw 'DC01 connectivity validation failed.'
}
$credential = Get-Credential -Message "Enter an authorized $DomainName domain-join credential"
Add-Computer -DomainName $DomainName -Server "dc01.$DomainName" -Credential $credential -Restart -Force
