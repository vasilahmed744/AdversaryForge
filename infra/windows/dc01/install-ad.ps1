[CmdletBinding()]
param(
    [string]$DomainName = 'ferrow.local',
    [string]$NetBiosName = 'FERROW',
    [string]$ExpectedIPv4 = '10.10.20.10',
    [securestring]$SafeModeAdministratorPassword
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force

Test-AfAdministrator
Assert-AfHostname -ExpectedHostname 'DC01'
if (-not (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -eq $ExpectedIPv4 })) {
    throw "Refusing to install AD DS: DC01 must first have the expected static address $ExpectedIPv4."
}
if (-not $SafeModeAdministratorPassword) {
    $SafeModeAdministratorPassword = Read-Host 'Enter the local DSRM password (not logged or stored)' -AsSecureString
}

Install-WindowsFeature -Name AD-Domain-Services, DNS -IncludeManagementTools | Out-Null
Write-AfProvisioningEvent -Event 'ad_ds_install_started' -Result 'success' -Fields @{ domain = $DomainName; hostname = $env:COMPUTERNAME }
Install-ADDSForest -DomainName $DomainName -DomainNetbiosName $NetBiosName -InstallDNS `
    -SafeModeAdministratorPassword $SafeModeAdministratorPassword -Force
