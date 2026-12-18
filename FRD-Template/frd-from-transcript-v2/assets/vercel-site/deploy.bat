@echo off
rem Deploys this folder to Vercel (production). First run: log in and link/create the project.
rem Set SITE_PASSWORD once: npx vercel env add SITE_PASSWORD production
setlocal
cd /d "%~dp0"
python publish.py
npx vercel deploy --prod
