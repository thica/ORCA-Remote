@echo off
setlocal EnableExtensions
rem (Re)starts ORCA on the target device and shows the log of the ORCA process
rem Usage: orca_run.cmd [--attach]
rem   --attach   do not restart ORCA, only show the log of the running ORCA process
rem The log filter can be set with LOGCAT_FILTER in orca_push.cfg

call "%~dp0orca_config.cmd" || exit /b 1
call "%~dp0orca_connect.cmd" || exit /b 1
set "ADB=adb -s %CFG_DEVICE%"

if /i not "%~1"=="--attach" (
    echo [Info] Restarting %CFG_PACKAGE% on %CFG_DEVICE%
    %ADB% shell am force-stop %CFG_PACKAGE%
    %ADB% logcat -c
    %ADB% shell am start -n %CFG_PACKAGE%/%CFG_ACTIVITY% >nul
)

rem Wait for the ORCA process
set /a WAITED=0
:WAIT_PID
set "PID="
for /f %%P in ('%ADB% shell pidof -s %CFG_PACKAGE% 2^>nul') do set "PID=%%P"
if not "%PID%"=="" goto :SHOW_LOG
if %WAITED% geq %CFG_START_WAIT% (
    if /i "%~1"=="--attach" (
        echo [Error] ORCA is not running on %CFG_DEVICE%
        exit /b 1
    )
    echo [Error] ORCA did not start within %CFG_START_WAIT% seconds, showing the full log
    %ADB% logcat
    exit /b 1
)
timeout /t 1 /nobreak >nul
set /a WAITED+=1
goto :WAIT_PID

:SHOW_LOG
echo [Info] Showing log of %CFG_PACKAGE% (pid %PID%), stop with Ctrl+C
%ADB% logcat --pid=%PID% %CFG_LOGCAT_FILTER%
exit /b 0
