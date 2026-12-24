@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0src\launch.ps1" -Action setup
exit /b %ERRORLEVEL%
