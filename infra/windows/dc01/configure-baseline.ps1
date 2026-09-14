[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot '..\powershell\common\AdversaryForge.Common.psm1') -Force
Import-Module GroupPolicy, ActiveDirectory
$profile = Import-AfRuntimeProfile -Path $RuntimeProfilePath
Test-AfAdministrator; Assert-AfHostname -ExpectedHostname $profile.DC01.Hostname; Assert-AfDomain -ExpectedDomain $profile.DomainName

function Ensure-AfGpo([string]$Name, [string]$Target) {
    if (-not (Get-GPO -Name $Name -ErrorAction SilentlyContinue)) { New-GPO -Name $Name | Out-Null }
    if (-not (Get-GPInheritance -Target $Target).GpoLinks | Where-Object { $_.DisplayName -eq $Name }) { New-GPLink -Name $Name -Target $Target | Out-Null }
}
$domainDn = (Get-ADDomain).DistinguishedName
Ensure-AfGpo -Name 'AF-DC01 Security Baseline' -Target "OU=Domain Controllers,$domainDn"
Ensure-AfGpo -Name 'AF-Workstation Security Baseline' -Target "OU=Workstations,$domainDn"
$dcGpo = 'AF-DC01 Security Baseline'; $wsGpo = 'AF-Workstation Security Baseline'
foreach ($gpo in @($dcGpo, $wsGpo)) {
    Set-GPRegistryValue -Name $gpo -Key 'HKLM\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging' -ValueName EnableScriptBlockLogging -Type DWord -Value 1
    Set-GPRegistryValue -Name $gpo -Key 'HKLM\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ModuleLogging' -ValueName EnableModuleLogging -Type DWord -Value 1
    Set-GPRegistryValue -Name $gpo -Key 'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit' -ValueName ProcessCreationIncludeCmdLine_Enabled -Type DWord -Value 1
}
Set-ADDefaultDomainPasswordPolicy -Identity $profile.DomainName -MinPasswordLength 14 -ComplexityEnabled $true -LockoutThreshold 10 -LockoutDuration '00:15:00' -LockoutObservationWindow '00:15:00'
Set-NetFirewallProfile -Profile Domain, Private, Public -Enabled True
Write-AfProvisioningEvent -Event 'baseline_gpo_configured' -Result 'success' -Fields @{ dc_gpo = $dcGpo; workstation_gpo = $wsGpo }
