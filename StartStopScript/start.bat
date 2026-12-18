@echo off
rem start the skills site. Double-click, or run from a terminal.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1"
if "%1"=="" pause
