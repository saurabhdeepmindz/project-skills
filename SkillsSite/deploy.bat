@echo off
rem Deploys the skills site to Vercel (production): rebuilds the pages from the latest skills first.
rem Needs ..\.env with VERCEL_TOKEN and PASSWORD (the site password). Run again after any skill changes.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0deploy.ps1" %*
if "%1"=="" pause
