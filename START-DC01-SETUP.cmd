@echo off
setlocal
set "AF_ROOT=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process PowerShell.exe -Verb RunAs -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File ""%AF_ROOT%infra\windows\dc01\deploy-dc01.ps1"" -RestartAfterPromotion -AutoContinueAfterReboot'"
if errorlevel 1 (echo ADVERSARYFORGE DC01 SETUP FAILED - UAC was declined or PowerShell could not start.& pause)
