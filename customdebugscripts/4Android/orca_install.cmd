@echo off
setlocal EnableExtensions EnableDelayedExpansion
rem Installs the ORCA debug APK on the target device and prepares it for orca_push
rem Usage: orca_install.cmd [--clean] [--nostart] [apk_file_or_folder]
rem   --clean     uninstall ORCA first (removes all app data, required if the signing key changed)
rem   --nostart   only install, do not start ORCA (e.g. to save a 'fresh_install' snapshot afterwards)
rem   default APK: newest *.apk in APK_DIR_WIN from orca_push.cfg
rem Without --nostart: starts ORCA once (p4a unpacks the code), then runs orca_push (pushes all files)

set "CLEAN="
set "NOSTART="
set "APK_SRC="
set "OUT_FILE=%TEMP%\orca_install.txt"
set "EXTRACT_TIMEOUT=90"

:PARSE_ARGS
if "%~1"=="" goto :ARGS_DONE
if /i "%~1"=="--clean" (
    set "CLEAN=1"
) else if /i "%~1"=="--nostart" (
    set "NOSTART=1"
) else (
    set "APK_SRC=%~1"
)
shift
goto :PARSE_ARGS
:ARGS_DONE

call "%~dp0orca_config.cmd" || exit /b 1
if not defined APK_SRC set "APK_SRC=%CFG_APK_DIR_WIN%"
call :FIND_APK || exit /b 1

call "%~dp0orca_connect.cmd" || exit /b 1
set "ADB=adb -s %CFG_DEVICE%"

if defined CLEAN (
    echo [Info] Uninstalling %CFG_PACKAGE% from %CFG_DEVICE%
    %ADB% uninstall %CFG_PACKAGE% >nul 2>&1
)

echo [Info] Installing %APK%
echo        on %CFG_DEVICE%
%ADB% install -r "%APK%" > "%OUT_FILE%" 2>&1
findstr /c:"Success" "%OUT_FILE%" >nul || (
    echo [Error] Installation failed:
    type "%OUT_FILE%"
    findstr /c:"INSTALL_FAILED_UPDATE_INCOMPATIBLE" "%OUT_FILE%" >nul && echo         Signing key changed: run again with --clean ^(removes the app data^)
    findstr /c:"INSTALL_FAILED_NO_MATCHING_ABIS" "%OUT_FILE%" >nul && echo         APK architecture does not match the device: build with the 'emu' profile ^(x86_64^) for the emulator
    exit /b 1
)
echo [OK] Installed

rem The installed code replaces everything pushed before, so the next push has to push all files
set "STAMP_ID=%CFG_DEVICE::=_%"
if exist "%~dp0orca_push_%STAMP_ID%.stamp" del "%~dp0orca_push_%STAMP_ID%.stamp"

if defined NOSTART (
    echo [OK] ORCA installed, not started
    exit /b 0
)

rem Start ORCA once, so p4a unpacks the python code into the app folder
echo [Info] Starting ORCA once to unpack the code
%ADB% shell am force-stop %CFG_PACKAGE%
%ADB% shell am start -n %CFG_PACKAGE%/%CFG_ACTIVITY% >nul
set /a WAITED=0
:WAIT_EXTRACT
%ADB% shell "run-as %CFG_PACKAGE% ls %CFG_APP_DIR%" 2>nul | findstr /b /c:"main.py" >nul && goto :EXTRACTED
if %WAITED% geq %EXTRACT_TIMEOUT% (
    echo [Error] Code was not unpacked to %CFG_APP_DIR% within %EXTRACT_TIMEOUT% seconds
    echo         Check with: adb -s %CFG_DEVICE% shell run-as %CFG_PACKAGE% ls -R files ^| more
    exit /b 1
)
timeout /t 2 /nobreak >nul
set /a WAITED+=2
goto :WAIT_EXTRACT

:EXTRACTED
echo [OK] Code unpacked
%ADB% shell am force-stop %CFG_PACKAGE%

rem Push all current sources, restart ORCA and show the log
call "%~dp0orca_push.cmd"
exit /b %ERRORLEVEL%

:FIND_APK
rem Sets APK from APK_SRC (an APK file, or a folder: newest *.apk in it)
set "APK="
if "%APK_SRC%"=="" (
    echo [Error] No APK given and APK_DIR_WIN is not set in orca_push.cfg
    exit /b 1
)
if exist "%APK_SRC%\" (
    for /f "delims=" %%F in ('dir /b /a-d /o-d "%APK_SRC%\*.apk" 2^>nul') do (
        set "APK=%APK_SRC%\%%F"
        goto :APK_FOUND
    )
    echo [Error] No APK found in %APK_SRC%
    exit /b 1
)
if exist "%APK_SRC%" (
    set "APK=%APK_SRC%"
    goto :APK_FOUND
)
echo [Error] APK not found: %APK_SRC%
exit /b 1
:APK_FOUND
exit /b 0
