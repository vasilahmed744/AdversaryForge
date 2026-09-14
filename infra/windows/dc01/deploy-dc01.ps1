[CmdletBinding()]
param([switch]$RestartAfterPromotion, [string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'install-ad.ps1') -RuntimeProfilePath $RuntimeProfilePath
if ($RestartAfterPromotion) { Restart-Computer -Force }
Write-Host 'Stage 1 complete. Reboot DC01, sign in as FERROW\Administrator, then run complete-dc01.ps1.'
