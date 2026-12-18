@echo off
rem status the skills site. Double-click, or run from a terminal.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0status.ps1"
if "%1"=="" pause
