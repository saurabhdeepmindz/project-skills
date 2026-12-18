# Builds the site and deploys it to Vercel production. Reads VERCEL_TOKEN and PASSWORD from ..\.env (never printed).
param([string]$Project = 'project-skills')
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$envFile = Join-Path $here '..\.env'
if (-not (Test-Path $envFile)) { Write-Host '[ERROR] ..\.env is missing (needs VERCEL_TOKEN and PASSWORD)'; exit 1 }
$cfg = @{}
Get-Content $envFile | ForEach-Object { if ($_ -match '^\s*([A-Za-z_]+)\s*=\s*(.*)$') { $cfg[$matches[1]] = $matches[2].Trim().Trim('"') } }
if (-not $cfg.VERCEL_TOKEN -or -not $cfg.PASSWORD) { Write-Host '[ERROR] .env must hold VERCEL_TOKEN and PASSWORD'; exit 1 }
$env:VERCEL_TOKEN = $cfg.VERCEL_TOKEN
Push-Location $here
try {
    python -I build_site.py; if ($LASTEXITCODE -ne 0) { throw 'build failed' }
    if (-not (Test-Path '.vercel\project.json')) { npx vercel link --yes --project $Project; if ($LASTEXITCODE -ne 0) { throw 'link failed' } }
    npx vercel env add SITE_PASSWORD production --value $cfg.PASSWORD --yes --force; if ($LASTEXITCODE -ne 0) { throw 'setting the password failed' }
    npx vercel deploy --prod --yes; if ($LASTEXITCODE -ne 0) { throw 'deploy failed' }
} finally { Pop-Location }
