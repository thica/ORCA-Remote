@echo off
setlocal EnableExtensions EnableDelayedExpansion
rem Pushes changed python files into a debuggable ORCA installation, restarts the app and shows its log
rem Usage:
rem   orca_push.cmd                       push all .py files changed since the last push to this device
rem   orca_push.cmd --all                 push all .py files
rem   orca_push.cmd ORCA\utils\Path.py    push the given files (relative to SRC_ROOT_WIN)
rem Requirements: debug APK installed once (android:debuggable="true"), adb in PATH,
rem               orca_push.cfg, orca_config.cmd and orca_connect.cmd next to this script

set "LIST_FILE=%TEMP%\orca_push_files.txt"

call "%~dp0orca_config.cmd" || exit /b 1
call "%~dp0orca_connect.cmd" || exit /b 1
set "ADB=adb -s %CFG_DEVICE%"

rem One stamp file per device, ':' is not allowed in file names
set "STAMP_ID=%CFG_DEVICE::=_%"
set "STAMP_FILE=%~dp0orca_push_%STAMP_ID%.stamp"

cd /d "%CFG_SRC_ROOT_WIN%" || (
    echo [Error] Source root not found: %CFG_SRC_ROOT_WIN%
    exit /b 1
)

rem Collect the files to push (no stamp file for this device yet: push all files)
if exist "%LIST_FILE%" del "%LIST_FILE%"
set "PUSH_ALL="
if "%~1"=="--all" set "PUSH_ALL=1"
if "%~1"=="" if not exist "%STAMP_FILE%" (
    echo [Info] First push to %CFG_DEVICE%, pushing all files
    set "PUSH_ALL=1"
)
if defined PUSH_ALL (
    powershell -NoProfile -Command "Get-ChildItem -Recurse -Filter *.py | Where-Object { $_.FullName -notmatch '__pycache__' } | ForEach-Object { Resolve-Path -Relative $_.FullName }" > "%LIST_FILE%"
) else if not "%~1"=="" (
    for %%F in (%*) do echo %%~F>> "%LIST_FILE%"
) else (
    powershell -NoProfile -Command "$s=(Get-Item -LiteralPath '%STAMP_FILE%').LastWriteTime; Get-ChildItem -Recurse -Filter *.py | Where-Object { $_.LastWriteTime -gt $s -and $_.FullName -notmatch '__pycache__' } | ForEach-Object { Resolve-Path -Relative $_.FullName }" > "%LIST_FILE%"
)

rem Verify the app directory, so we do not push into the void
%ADB% shell "run-as %CFG_PACKAGE% ls %CFG_APP_DIR%" 2>nul | findstr /b /c:"main.py" >nul || (
    echo [Error] %CFG_APP_DIR%/main.py^(c^) not found in %CFG_PACKAGE% on %CFG_DEVICE%
    echo         Is the DEBUG APK installed (run-as does not work with release builds^) and was ORCA started once?
    echo         Check with: adb -s %CFG_DEVICE% shell run-as %CFG_PACKAGE% ls -R files ^| more
    exit /b 1
)

set "COUNT=0"
if exist "%LIST_FILE%" (
    for /f "usebackq delims=" %%F in ("%LIST_FILE%") do (
        set "REL=%%F"
        set "REL=!REL:\=/!"
        if "!REL:~0,2!"=="./" set "REL=!REL:~2!"
        call :PUSH_FILE "!REL!" || (
            echo [Error] Push failed: !REL!
            exit /b 1
        )
        set /a COUNT+=1
    )
)
if "%COUNT%"=="0" echo [Info] No changed files, just restarting
type nul > "%STAMP_FILE%"

rem Restart ORCA and show its log
call "%~dp0orca_run.cmd"
exit /b %ERRORLEVEL%

:PUSH_FILE
rem Pushes one file (path relative to the source root, forward slashes) into the app folder
set "FILE=%~1"
echo [Info] Pushing %FILE%
%ADB% push "%FILE%" %CFG_DEVICE_TMP% >nul || exit /b 1
%ADB% shell "run-as %CFG_PACKAGE% sh -c 'mkdir -p $(dirname %CFG_APP_DIR%/%FILE%) && cp %CFG_DEVICE_TMP% %CFG_APP_DIR%/%FILE%'" || exit /b 1
exit /b 0
