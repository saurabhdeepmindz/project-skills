@echo off
setlocal EnableExtensions EnableDelayedExpansion

rem ===========================================================================
rem  start-vercel.bat
rem  Publishes the {{SITE_LABEL}} ({{SITE_DIR}}) to Vercel.
rem
rem  Usage:
rem     start-vercel.bat            Deploy the {{SITE_DIR}} folder as it is now
rem     start-vercel.bat rebuild    Rebuild {{SITE_DIR}}\Delivery from docs\ first, then deploy
rem  Also brings the full site back after pause-vercel.bat.
rem
rem  Reads VERCEL_TOKEN from .env in the project root (falls back to {{SITE_DIR}}\.env).
rem  The token is passed as an environment variable and is never printed.
rem  Writes a timestamped log to .\logs\start-DD-MMM-YYYY-HH-MM-SS.log
rem ===========================================================================

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"
for %%I in ("%SCRIPT_DIR%\..") do set "ROOT_DIR=%%~fI"
set "SITE_DIR=%ROOT_DIR%\{{SITE_DIR}}"
set "LOG_DIR=%SCRIPT_DIR%\logs"
set "PROJECT_NAME={{PROJECT_NAME}}"
set "TEAM_SCOPE={{VERCEL_SCOPE}}"
set "LIVE_URL=https://%PROJECT_NAME%.vercel.app"
set "EXITCODE=0"

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
call :timestamp
set "LOGFILE=%LOG_DIR%\start-%TS%.log"

call :log "==========================================================="
call :log "START  ::  %TS%"
call :log "==========================================================="
call :log "Site folder    : %SITE_DIR%"
call :log "Vercel project : %PROJECT_NAME%"
call :log "Log file       : %LOGFILE%"

if not exist "%SITE_DIR%\index.html" (
    call :log "[ERROR] index.html not found in %SITE_DIR%"
    goto fail
)
if not exist "%SITE_DIR%\middleware.js" (
    call :log "[ERROR] middleware.js (the password gate) not found - deployment aborted."
    goto fail
)

call :load_token || goto fail
call :require_cli || goto fail

if /i "%~1"=="rebuild" (
    call :log "Rebuilding {{SITE_DIR}}\Delivery ..."
    where python >nul 2>&1
    if errorlevel 1 (
        call :log "[ERROR] python not found on PATH; cannot rebuild."
        goto fail
    )
    python "%SCRIPT_DIR%\build\rebuild_site.py" >> "%LOGFILE%" 2>&1
    if errorlevel 1 (
        call :log "[ERROR] Rebuild failed. See the log."
        goto fail
    )
    call :log "Rebuild finished (link check result is in the log)."
)

if not exist "%SITE_DIR%\.vercel\project.json" (
    call :log "No .vercel link found - linking to %PROJECT_NAME% ..."
    call vercel link --yes --scope %TEAM_SCOPE% --project %PROJECT_NAME% --cwd "%SITE_DIR%" >> "%LOGFILE%" 2>&1 < NUL
    if errorlevel 1 (
        call :log "[ERROR] vercel link failed."
        goto fail
    )
)

call :log "-----------------------------------------------------------"
call :log "Deploying to Vercel production..."
set "TMPOUT=%TEMP%\vercel-deploy-%TS%.txt"
call vercel deploy --prod --yes --scope %TEAM_SCOPE% --cwd "%SITE_DIR%" > "%TMPOUT%" 2>&1 < NUL
set "RC=!ERRORLEVEL!"
type "%TMPOUT%" >> "%LOGFILE%"
del /q "%TMPOUT%" >nul 2>&1
if not "!RC!"=="0" (
    call :log "[ERROR] vercel deploy failed with exit code !RC! (see the log)"
    goto fail
)
call :log "Deployment finished. Production alias: %LIVE_URL%"

rem The site is password protected: 401 without the password means the gate is working.
call :http_status "%LIVE_URL%"
call :log "HTTP check (no password) = !HTTP!   (401 is expected: the gate is on)"
if "!HTTP!"=="401" (
    call :log "[OK] Site is LIVE and password protected."
) else (
    call :log "[WARN] Expected 401 without a password but got !HTTP!. Check middleware.js and the PASSWORD setting."
)
goto done

:load_token
set "VERCEL_TOKEN="
for %%E in ("%ROOT_DIR%\.env" "%SITE_DIR%\.env") do (
    if not defined VERCEL_TOKEN if exist "%%~E" (
        for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%%~E") do (
            if /i "%%~A"=="VERCEL_TOKEN" set "VERCEL_TOKEN=%%B"
        )
    )
)
if not defined VERCEL_TOKEN (
    call :log "VERCEL_TOKEN not set in .env - using the logged-in Vercel CLI session."
    exit /b 0
)
call :log "Loaded VERCEL_TOKEN from .env (value masked: !VERCEL_TOKEN:~0,6!********)"
exit /b 0

:require_cli
where vercel >nul 2>&1
if not errorlevel 1 (
    call :log "Vercel CLI present."
    exit /b 0
)
call :log "Vercel CLI not found - installing globally with: npm install -g vercel"
call npm install -g vercel >> "%LOGFILE%" 2>&1
where vercel >nul 2>&1
if errorlevel 1 (
    call :log "[ERROR] Could not install the Vercel CLI. Is Node.js/npm on PATH?"
    exit /b 1
)
exit /b 0

:http_status
set "HTTP=ERR"
for /f "usebackq delims=" %%S in (`powershell -NoProfile -Command "try{(Invoke-WebRequest -Uri '%~1' -UseBasicParsing -TimeoutSec 30).StatusCode}catch{if($_.Exception.Response){[int]$_.Exception.Response.StatusCode}else{'ERR'}}"`) do set "HTTP=%%S"
exit /b 0

:timestamp
set "TS="
for /f "usebackq delims=" %%T in (`powershell -NoProfile -Command "(Get-Date).ToString('dd-MMM-yyyy-HH-mm-ss',[Globalization.CultureInfo]::InvariantCulture).ToUpper()"`) do set "TS=%%T"
if not defined TS set "TS=run"
exit /b 0

:log
set "MSG=%~1"
echo(!MSG!
>>"%LOGFILE%" echo([%TIME%] !MSG!
set "MSG="
exit /b 0

:fail
set "EXITCODE=1"
call :log "[FAILED] start-vercel.bat did not complete successfully."

:done
call :log "-----------------------------------------------------------"
call :log "END    ::  exit code %EXITCODE%"
endlocal & exit /b %EXITCODE%
