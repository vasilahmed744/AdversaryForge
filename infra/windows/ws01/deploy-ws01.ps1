[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'join-domain.ps1') -RuntimeProfilePath $RuntimeProfilePath -NoRestart
Write-Host 'WS01 joined successfully. Reboot WS01, then run validate-all.ps1.'
