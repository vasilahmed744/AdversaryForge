[CmdletBinding()]
param([string]$OutputDirectory = (Join-Path (Split-Path $PSScriptRoot -Parent) 'dist'))
Set-StrictMode -Version Latest; $ErrorActionPreference='Stop'
$root = Split-Path $PSScriptRoot -Parent; $package = Join-Path $OutputDirectory 'AdversaryForge-WS01-Setup'
Remove-Item $package -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Path $package -Force | Out-Null
Copy-Item "$root\START-WS01-SETUP.cmd", "$root\FINISH-WS01-SETUP.cmd" -Destination $package
New-Item -ItemType Directory -Path "$package\infra\windows" -Force | Out-Null
Copy-Item "$root\infra\windows\config", "$root\infra\windows\powershell", "$root\infra\windows\ws01" -Destination "$package\infra\windows" -Recurse
Compress-Archive -Path "$package\*" -DestinationPath (Join-Path $OutputDirectory 'AdversaryForge-WS01-Setup.zip') -Force
Write-Host "PASS: package created at $package"
