[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'configure-dns.ps1') -RuntimeProfilePath $RuntimeProfilePath
& (Join-Path $PSScriptRoot 'provision-directory.ps1')
$initialUserPassword = Read-Host 'Enter temporary synthetic-user bootstrap password' -AsSecureString
$serviceAccountPassword = Read-Host 'Enter service-account bootstrap password' -AsSecureString
& (Join-Path $PSScriptRoot 'provision-directory.ps1') -CreateUsers -CreateServiceAccounts -InitialUserPassword $initialUserPassword -ServiceAccountPassword $serviceAccountPassword
& (Join-Path $PSScriptRoot 'configure-baseline.ps1') -RuntimeProfilePath $RuntimeProfilePath
& (Join-Path $PSScriptRoot 'validate-all.ps1') -RuntimeProfilePath $RuntimeProfilePath
Write-Host 'PASS: DC01 Phase 5 completion workflow finished.'
Remove-ItemProperty -Path 'HKLM:\Software\Microsoft\Windows\CurrentVersion\RunOnce' -Name 'AdversaryForgeDc01Finish' -ErrorAction SilentlyContinue
