# Rebuilds the pages from the latest skills, then starts the skills site on port 8090.
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$run = Join-Path $here 'run'
New-Item -ItemType Directory -Force -Path $run | Out-Null
$port = 8090
if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) { Write-Host "[SKIP] already running on port $port"; Write-Host "Open: http://localhost:$port/"; exit 0 }
python -I (Join-Path $here '..\SkillsSite\build_site.py'); if ($LASTEXITCODE -ne 0) { Write-Host '[FAIL] page build failed'; exit 1 }
$out = Join-Path $run 'site.log'; $err = Join-Path $run 'site.err.log'
$p = Start-Process -FilePath python -ArgumentList @(('"' + (Join-Path $here 'serve_site.py') + '"'), $port) -WorkingDirectory $here -WindowStyle Hidden -PassThru -RedirectStandardOutput $out -RedirectStandardError $err
Set-Content -Path (Join-Path $run 'site.pid') -Value $p.Id
for ($i = 0; $i -lt 40 -and -not (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 500 }
if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) { Write-Host "[OK]   site started (PID $($p.Id))"; Write-Host "Open: http://localhost:$port/"; Write-Host 'Stop with: stop.bat' } else { Write-Host "[FAIL] did not start; see $err"; exit 1 }
