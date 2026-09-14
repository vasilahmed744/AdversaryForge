@echo off
set "AF_ROOT=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%AF_ROOT%tools\build-dc01-iso.ps1"
if errorlevel 1 (echo ISO build did not complete. Read the message above; the package/ZIP fallback may still be ready.& pause)
