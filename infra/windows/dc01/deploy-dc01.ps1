[CmdletBinding()]
param([switch]$RestartAfterPromotion, [switch]$AutoContinueAfterReboot, [string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'install-ad.ps1') -RuntimeProfilePath $RuntimeProfilePath
if ($AutoContinueAfterReboot) {
    $finish = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\FINISH-DC01-SETUP.cmd')).Path
    New-ItemProperty -Path 'HKLM:\Software\Microsoft\Windows\CurrentVersion\RunOnce' -Name 'AdversaryForgeDc01Finish' -Value "cmd.exe /c `"$finish`"" -Force | Out-Null
}
if ($RestartAfterPromotion) { Restart-Computer -Force }
Write-Host 'Stage 1 complete. Reboot DC01, sign in as FERROW\Administrator, then run complete-dc01.ps1.'
