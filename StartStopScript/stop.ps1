# Stops what start.ps1 started: by the saved process number, then by port as a safety net.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$pidFile = Join-Path $here 'run\site.pid'
if (Test-Path $pidFile) {
    $id = [int](Get-Content $pidFile)
    if (Get-Process -Id $id -ErrorAction SilentlyContinue) { Stop-Process -Id $id -Force; Write-Host "[OK]   stopped site (PID $id)" } else { Write-Host '[--]   site was not running' }
    Remove-Item $pidFile -Force
} else { Write-Host '[--]   no saved process number' }
Get-NetTCPConnection -State Listen -LocalPort 8090 -ErrorAction SilentlyContinue | ForEach-Object {
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$($_.OwningProcess)"
    if ($proc.CommandLine -match 'serve_site\.py') { Stop-Process -Id $_.OwningProcess -Force; Write-Host '[OK]   stopped leftover on port 8090' }
}
