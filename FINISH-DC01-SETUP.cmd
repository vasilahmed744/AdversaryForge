@echo off
setlocal
set "AF_ROOT=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "Start-Process PowerShell.exe -Verb RunAs -ArgumentList '-NoProfile -ExecutionPolicy Bypass -File ""%AF_ROOT%infra\windows\dc01\complete-dc01.ps1""' -Wait"
if errorlevel 1 (echo ADVERSARYFORGE DC01 FINISH FAILED.& pause)
