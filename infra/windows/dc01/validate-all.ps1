[CmdletBinding()]
param([string]$RuntimeProfilePath = (Join-Path $PSScriptRoot '..\config\lab-runtime.psd1'))
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
try {
    & (Join-Path $PSScriptRoot 'validate-dc.ps1') -RuntimeProfilePath $RuntimeProfilePath | Out-Null
    & (Join-Path $PSScriptRoot '..\powershell\validation\validate-directory.ps1') | Out-Null
    Import-Module GroupPolicy
    foreach ($gpo in 'AF-DC01 Security Baseline', 'AF-Workstation Security Baseline') { if (-not (Get-GPO -Name $gpo -ErrorAction SilentlyContinue)) { throw "Missing baseline GPO: $gpo" } }
    Write-Host 'PASS: DC01 hostname, network, AD DS, DNS, directory objects, memberships, and baseline GPOs validated.'
}
catch { Write-Host "FAIL: $($_.Exception.Message)"; exit 1 }
