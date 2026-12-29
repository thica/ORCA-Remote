@echo off
rem Reads orca_push.cfg into CFG_* variables of the calling script
rem No setlocal on purpose, the variables must survive in the caller
rem 'call set' expands environment variables like %LOCALAPPDATA% inside the config values

if not exist "%~dp0orca_push.cfg" (
    echo [Error] Config not found: %~dp0orca_push.cfg
    exit /b 1
)
for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%~dp0orca_push.cfg") do call set "CFG_%%A=%%B"

if "%CFG_ANDROID_SDK_WIN%"=="" set "CFG_ANDROID_SDK_WIN=%LOCALAPPDATA%\Android\Sdk"
if "%CFG_AVD_NAME%"=="" set "CFG_AVD_NAME=ORCA_API36_Tablet"
if "%CFG_EMULATOR_PORT%"=="" set "CFG_EMULATOR_PORT=5554"
if "%CFG_BOOT_TIMEOUT%"=="" set "CFG_BOOT_TIMEOUT=180"
if "%CFG_START_WAIT%"=="" set "CFG_START_WAIT=15"
exit /b 0
