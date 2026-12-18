@echo off
setlocal EnableExtensions EnableDelayedExpansion

rem ===========================================================================
rem  pause-vercel.bat
rem  Takes the live documents site offline for a while: visitors see
rem  "This review site is paused". Nothing is deleted. Undo with start-vercel.bat.
rem ===========================================================================

set "SCRIPT_DIR=%~dp0"
if "%SCRIPT_DIR:~-1%"=="\" set "SCRIPT_DIR=%SCRIPT_DIR:~0,-1%"
for %%I in ("%SCRIPT_DIR%\..") do set "ROOT_DIR=%%~fI"
set "SITE_DIR=%ROOT_DIR%\{{SITE_DIR}}"
set "LOG_DIR=%SCRIPT_DIR%\logs"
set "TEAM_SCOPE={{VERCEL_SCOPE}}"
set "EXITCODE=0"

if not exist "%LOG_DIR%" mkdir "%LOG_DIR%"
for /f "usebackq delims=" %%T in (`powershell -NoProfile -Command "(Get-Date).ToString('dd-MMM-yyyy-HH-mm-ss',[Globalization.CultureInfo]::InvariantCulture).ToUpper()"`) do set "TS=%%T"
set "LOGFILE=%LOG_DIR%\pause-%TS%.log"

echo Pausing the live site (nothing is deleted)...
echo [%TIME%] pause started>>"%LOGFILE%"

set "VERCEL_TOKEN="
for %%E in ("%ROOT_DIR%\.env" "%SITE_DIR%\.env") do (
    if not defined VERCEL_TOKEN if exist "%%~E" (
        for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%%~E") do (
            if /i "%%~A"=="VERCEL_TOKEN" set "VERCEL_TOKEN=%%B"
        )
    )
)

if not exist "%SITE_DIR%\.vercel\project.json" (
    echo [ERROR] %SITE_DIR%\.vercel\project.json not found. Run start-vercel.bat once first.
    exit /b 1
)

rem Build a temporary folder holding only the paused page and the project link.
set "TMPSITE=%TEMP%\pdfi-paused-%TS%"
mkdir "%TMPSITE%\.vercel" >nul 2>&1
copy /y "%SCRIPT_DIR%\paused-site\index.html" "%TMPSITE%\index.html" >nul
copy /y "%SITE_DIR%\.vercel\project.json" "%TMPSITE%\.vercel\project.json" >nul

call vercel deploy --prod --yes --scope %TEAM_SCOPE% --cwd "%TMPSITE%" >> "%LOGFILE%" 2>&1 < NUL
set "RC=!ERRORLEVEL!"
rmdir /s /q "%TMPSITE%" >nul 2>&1
if not "!RC!"=="0" (
    echo [ERROR] Pause failed with exit code !RC!. See %LOGFILE%
    exit /b 1
)
echo [OK] The live site now shows the paused page. Run start-vercel.bat to bring it back.
endlocal & exit /b 0
