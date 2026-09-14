[CmdletBinding()]
param([string]$OutputDirectory = (Join-Path (Split-Path $PSScriptRoot -Parent) 'dist'))
Set-StrictMode -Version Latest; $ErrorActionPreference='Stop'
$root = Split-Path $PSScriptRoot -Parent; $package = Join-Path $OutputDirectory 'AdversaryForge-DC01-Setup'
Remove-Item $package -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $package -Force | Out-Null
Copy-Item "$root\START-DC01-SETUP.cmd", "$root\FINISH-DC01-SETUP.cmd" -Destination $package
New-Item -ItemType Directory -Path (Join-Path $package 'infra') -Force | Out-Null
Copy-Item "$root\infra\windows" -Destination (Join-Path $package 'infra\windows') -Recurse
Copy-Item "$root\infra\active-directory" -Destination (Join-Path $package 'infra\active-directory') -Recurse
Copy-Item "$root\docs\windows-lab-quickstart.md" -Destination $package
Compress-Archive -Path "$package\*" -DestinationPath (Join-Path $OutputDirectory 'AdversaryForge-DC01-Setup.zip') -Force
Write-Host "PASS: package created at $package"
