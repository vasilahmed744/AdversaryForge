[CmdletBinding()]
param([string]$OutputDirectory = (Join-Path (Split-Path $PSScriptRoot -Parent) 'dist'))

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
& (Join-Path $PSScriptRoot 'build-dc01-package.ps1') -OutputDirectory $OutputDirectory
$package = Join-Path $OutputDirectory 'AdversaryForge-DC01-Setup'
$iso = Join-Path $OutputDirectory 'AdversaryForge-DC01-Setup.iso'
$required = 'START-DC01-SETUP.cmd', 'FINISH-DC01-SETUP.cmd', 'infra\windows\dc01\deploy-dc01.ps1', 'infra\windows\dc01\complete-dc01.ps1', 'infra\windows\config\lab-runtime.psd1', 'infra\active-directory\users.csv'
$missing = $required | Where-Object { -not (Test-Path (Join-Path $package $_)) }
if ($missing) { throw "Package validation failed; missing: $($missing -join ', ')" }
$forbidden = Get-ChildItem $package -Recurse -File | Where-Object { $_.Name -match '^(\.env|ntds\.dit|SAM|SYSTEM|SECURITY)$' -or $_.Extension -match '^\.(vmdk|vhd|vhdx|key|pfx|kirbi|ccache|log)$' }
if ($forbidden) { throw "Package validation failed; forbidden files: $($forbidden.FullName -join ', ')" }
$candidates = @((Get-Command oscdimg.exe -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source -ErrorAction SilentlyContinue), 'C:\Program Files (x86)\Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\amd64\Oscdimg\oscdimg.exe', 'C:\Program Files (x86)\Windows Kits\10\Assessment and Deployment Kit\Deployment Tools\x86\Oscdimg\oscdimg.exe') | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
if (-not $candidates) {
    Write-Warning "ISO NOT CREATED: Microsoft oscdimg.exe was not found. Validated package is ready at $package and ZIP fallback is ready in $OutputDirectory."
    exit 2
}
& $candidates -m -o -u2 -udfver102 -lADVERSARYFORGE_DC01 $package $iso
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $iso)) { throw 'oscdimg failed to create the ISO.' }
Write-Host "PASS: Windows-readable UDF ISO created at $iso"
