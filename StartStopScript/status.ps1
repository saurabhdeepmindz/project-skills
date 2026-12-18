$up = [bool](Get-NetTCPConnection -State Listen -LocalPort 8090 -ErrorAction SilentlyContinue)
Write-Host ("{0,-14} {1,-8} {2}" -f 'Skills site', $(if ($up) { 'RUNNING' } else { 'stopped' }), 'http://localhost:8090/')
