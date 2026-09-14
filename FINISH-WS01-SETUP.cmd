@echo off
set "AF_ROOT=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process PowerShell.exe -Verb RunAs -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File ""%AF_ROOT%infra\windows\ws01\validate-all.ps1"" -Wait"
