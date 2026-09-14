[CmdletBinding()]
param(
    [string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'),
    [securestring]$SafeModeAdministratorPassword
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force

$profile = Import-AfRuntimeProfile -Path $RuntimeProfilePath
Test-AfAdministrator
Assert-AfHostname -ExpectedHostname $profile.DC01.Hostname
Assert-AfIPv4Configuration -ExpectedIPv4 $profile.DC01.IPv4Address -ExpectedPrefixLength $profile.DC01.PrefixLength -ExpectedDnsServer $profile.DC01.DnsServer -ExpectedGateway $profile.DC01.DefaultGateway

$computerSystem = Get-CimInstance Win32_ComputerSystem
if ($computerSystem.PartOfDomain -and -not (Get-WindowsFeature -Name AD-Domain-Services).Installed) {
    throw "Refusing promotion: DC01 is already joined to $($computerSystem.Domain), not a fresh forest target."
}

Install-WindowsFeature -Name AD-Domain-Services, DNS -IncludeManagementTools | Out-Null
Import-Module ActiveDirectory
$existingDomain = $null
try { $existingDomain = Get-ADDomain -ErrorAction Stop } catch { }
if ($existingDomain) {
    $localDomainController = Get-ADDomainController -Identity $env:COMPUTERNAME -ErrorAction SilentlyContinue
    if ($existingDomain.DNSRoot -eq $profile.DomainName -and $localDomainController) {
        Write-AfProvisioningEvent -Event 'ad_ds_promotion_skipped' -Result 'already_promoted' -Fields @{ domain = $profile.DomainName; hostname = $env:COMPUTERNAME }
        return
    }
    throw "Refusing promotion: this server is already joined to $($existingDomain.DNSRoot), but is not the expected promoted DC01."
}
if (-not $SafeModeAdministratorPassword) {
    $SafeModeAdministratorPassword = Read-Host 'Enter the local DSRM password (not logged or stored)' -AsSecureString
}

Write-AfProvisioningEvent -Event 'ad_ds_promotion_started' -Result 'success' -Fields @{ domain = $profile.DomainName; hostname = $env:COMPUTERNAME; dns = $profile.DC01.DnsServer }
Install-ADDSForest -DomainName $profile.DomainName -DomainNetbiosName $profile.NetBiosName -InstallDNS `
    -SafeModeAdministratorPassword $SafeModeAdministratorPassword -NoRebootOnCompletion -Force
Write-AfProvisioningEvent -Event 'ad_ds_promotion_completed' -Result 'reboot_required' -Fields @{ domain = $profile.DomainName; hostname = $env:COMPUTERNAME }
Write-Host 'Promotion completed. Reboot DC01, then sign in as FERROW\Administrator before running validation or directory provisioning.'
