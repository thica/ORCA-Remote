@echo off
setlocal EnableExtensions
rem Starts the ORCA test emulator (if not already running) and waits until Android has finished booting
rem Reads ANDROID_SDK_WIN and AVD_NAME from orca_push.cfg (same folder)

set "SCRIPT_DIR=%~dp0"
set "CFG_FILE=%SCRIPT_DIR%orca_push.cfg"
rem 'call set' expands environment variables like %LOCALAPPDATA% inside the config values
if exist "%CFG_FILE%" for /f "usebackq eol=# tokens=1,* delims==" %%A in ("%CFG_FILE%") do call set "CFG_%%A=%%B"

if "%CFG_ANDROID_SDK_WIN%"=="" set "CFG_ANDROID_SDK_WIN=%LOCALAPPDATA%\Android\Sdk"
if "%CFG_AVD_NAME%"=="" set "CFG_AVD_NAME=ORCA_API36_Tablet"
if "%CFG_BOOT_TIMEOUT%"=="" set "CFG_BOOT_TIMEOUT=180"

set "EMULATOR_EXE=%CFG_ANDROID_SDK_WIN%\emulator\emulator.exe"
set "ADB_EXE=%CFG_ANDROID_SDK_WIN%\platform-tools\adb.exe"

if not exist "%EMULATOR_EXE%" (
    echo [Error] Emulator not found: %EMULATOR_EXE%
    echo         Install it in Android Studio: SDK Manager - SDK Tools - Android Emulator
    exit /b 1
)
if not exist "%ADB_EXE%" (
    echo [Error] adb not found: %ADB_EXE%
    echo         Install it in Android Studio: SDK Manager - SDK Tools - Android SDK Platform-Tools
    exit /b 1
)

rem Already running? (-e targets the emulator, even if a phone is connected as well)
"%ADB_EXE%" -e get-state 2>nul | findstr /c:"device" >nul && (
    echo [Info] Emulator is already running
    goto :WAIT_BOOT
)

rem Check that the AVD exists
"%EMULATOR_EXE%" -list-avds | findstr /x /c:"%CFG_AVD_NAME%" >nul || (
    echo [Error] AVD "%CFG_AVD_NAME%" not found, available AVDs:
    "%EMULATOR_EXE%" -list-avds
    exit /b 1
)

echo [Info] Starting emulator %CFG_AVD_NAME%
start "ORCA Emulator" "%EMULATOR_EXE%" -avd %CFG_AVD_NAME%

echo [Info] Waiting for device
"%ADB_EXE%" -e wait-for-device

:WAIT_BOOT
set /a WAITED=0
:WAIT_BOOT_LOOP
set "BOOTED="
for /f %%B in ('call "%ADB_EXE%" -e shell getprop sys.boot_completed 2^>nul') do set "BOOTED=%%B"
if "%BOOTED%"=="1" goto :READY
if %WAITED% geq %CFG_BOOT_TIMEOUT% (
    echo [Error] Emulator did not finish booting within %CFG_BOOT_TIMEOUT% seconds
    exit /b 1
)
timeout /t 2 /nobreak >nul
set /a WAITED+=2
goto :WAIT_BOOT_LOOP

:READY
echo [OK] Emulator is ready
exit /b 0
