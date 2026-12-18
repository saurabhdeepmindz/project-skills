@echo off
setlocal EnableExtensions
rem ===========================================================================
rem  vercel-menu.bat - double-click this when you do not remember the commands.
rem ===========================================================================
:menu
cls
echo ===========================================================================
echo   {{SITE_LABEL}} on Vercel  -  what do you want to do?
echo   Live URL : https://{{PROJECT_NAME}}.vercel.app   (password protected)
echo ===========================================================================
echo.
echo   1  Publish / update the live site            start-vercel.bat
echo        Deploys {{SITE_DIR}} as it is. Also brings the site back after a pause.
echo.
echo   2  Rebuild from docs, then publish           start-vercel.bat rebuild
echo        Copies the latest documents into {{SITE_DIR}}\Delivery, then deploys.
echo.
echo   3  Pause the live site (nothing is deleted)  pause-vercel.bat
echo        Visitors see "This review site is paused". Undo with option 1.
echo.
echo   0  Exit
echo.
set "C="
set /p "C=  Type a number and press Enter: "
if "%C%"=="1" ( call "%~dp0start-vercel.bat" & goto after )
if "%C%"=="2" ( call "%~dp0start-vercel.bat" rebuild & goto after )
if "%C%"=="3" ( call "%~dp0pause-vercel.bat" & goto after )
if "%C%"=="0" goto :eof
echo   "%C%" is not one of the options.
:after
echo.
pause
goto menu
