@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-uipath.ps1" %*
if errorlevel 1 pause
