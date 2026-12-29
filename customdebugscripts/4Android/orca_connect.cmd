@echo off
setlocal EnableExtensions EnableDelayedExpansion
rem Selects and connects the target device, waits until it has finished booting
rem and returns its adb serial in CFG_DEVICE of the calling script
rem
rem Usage: orca_connect.cmd [emulator]
rem
rem DEVICE in orca_push.cfg set   : use exactly this device
rem                                 (emulator-NNNN is started, host:port is connected via network)
rem DEVICE empty (automatic mode) : 1. a connected real device (USB or network)
rem                                 2. a running emulator
rem                                 3. start the emulator
rem Parameter 'emulator'          : always use the emulator (e.g. for snapshots), start it if required

call "%~dp0orca_config.cmd" || exit /b 1
set "DEV=%CFG_DEVICE%"
set "MODE=%~1"

adb start-server >nul 2>&1
call :SCAN_DEVICES

if /i "%MODE%"=="emulator" goto :MODE_EMULATOR
if not "%DEV%"=="" goto :MODE_EXPLICIT

rem ---- automatic mode ----
if %COUNT_REAL% gtr 1 (
    echo [Error] More than one real device connected:%REAL_LIST%
    echo         Disconnect one or set DEVICE in orca_push.cfg
    exit /b 1
)
if %COUNT_REAL% equ 1 (
    set "DEV=%REAL_DEV%"
    echo [Info] Using connected device !DEV!
    goto :WAIT_BOOT
)
if not "%EMU_DEV%"=="" (
    set "DEV=%EMU_DEV%"
    echo [Info] Using running emulator !DEV!
    goto :WAIT_BOOT
)
if not "%UNAUTH_DEV%"=="" (
    echo [Error] Device %UNAUTH_DEV% is connected but not authorized
    echo         Accept the 'Allow USB debugging' prompt on the device and try again
    exit /b 1
)
set "DEV=emulator-%CFG_EMULATOR_PORT%"
goto :START_EMULATOR

rem ---- emulator mode ----
:MODE_EMULATOR
if not "%EMU_DEV%"=="" (
    set "DEV=%EMU_DEV%"
    echo [Info] Using running emulator !DEV!
    goto :WAIT_BOOT
)
set "DEV=emulator-%CFG_EMULATOR_PORT%"
goto :START_EMULATOR

rem ---- explicit device from orca_push.cfg ----
:MODE_EXPLICIT
call :GET_STATE
if "%STATE%"=="device" (
    echo [Info] Using configured device %DEV%
    goto :WAIT_BOOT
)
if /i "%DEV:~0,9%"=="emulator-" goto :START_EMULATOR
echo %DEV%| findstr /c:":" >nul && goto :CONNECT_NETWORK
echo [Error] Configured USB device %DEV% is not available (state: %STATE%)
echo         Check the cable, USB debugging and: adb devices
exit /b 1

:CONNECT_NETWORK
echo [Info] Connecting to %DEV%
adb connect %DEV%
call :GET_STATE
if "%STATE%"=="device" goto :WAIT_BOOT
echo [Error] Could not connect to %DEV% (state: %STATE%)
echo         Wireless debugging enabled? Pairing done (adb pair)? Prompt on the device accepted?
exit /b 1

:START_EMULATOR
set "PORT=%DEV:~9%"
set "EMULATOR_EXE=%CFG_ANDROID_SDK_WIN%\emulator\emulator.exe"
if not exist "%EMULATOR_EXE%" (
    echo [Error] Emulator not found: %EMULATOR_EXE%
    echo         Install it in Android Studio: SDK Manager - SDK Tools - Android Emulator
    exit /b 1
)
"%EMULATOR_EXE%" -list-avds | findstr /x /c:"%CFG_AVD_NAME%" >nul || (
    echo [Error] AVD "%CFG_AVD_NAME%" not found, available AVDs:
    "%EMULATOR_EXE%" -list-avds
    exit /b 1
)
echo [Info] Starting emulator %CFG_AVD_NAME% as %DEV%
start "ORCA Emulator" "%EMULATOR_EXE%" -avd %CFG_AVD_NAME% -port %PORT%
echo [Info] Waiting for %DEV%
adb -s %DEV% wait-for-device

:WAIT_BOOT
set /a WAITED=0
:WAIT_BOOT_LOOP
set "BOOTED="
for /f %%B in ('adb -s %DEV% shell getprop sys.boot_completed 2^>nul') do set "BOOTED=%%B"
if "%BOOTED%"=="1" goto :READY
if %WAITED% geq %CFG_BOOT_TIMEOUT% (
    echo [Error] %DEV% did not finish booting within %CFG_BOOT_TIMEOUT% seconds
    exit /b 1
)
timeout /t 2 /nobreak >nul
set /a WAITED+=2
goto :WAIT_BOOT_LOOP

:READY
rem Wake up the screen and dismiss the (swipe) lock screen, otherwise the device stays black
adb -s %DEV% shell input keyevent KEYCODE_WAKEUP >nul 2>&1
adb -s %DEV% shell wm dismiss-keyguard >nul 2>&1
rem Emulator only: keep the screen on (not on real devices, as this changes a persistent setting)
if /i "%DEV:~0,9%"=="emulator-" adb -s %DEV% shell svc power stayon true >nul 2>&1
echo [OK] %DEV% is ready
rem Hand the selected device over to the caller
endlocal & set "CFG_DEVICE=%DEV%"
exit /b 0

:SCAN_DEVICES
rem Sorts all devices reported by 'adb devices' into real devices, emulators and unauthorized devices
set /a COUNT_REAL=0
set "REAL_DEV="
set "REAL_LIST="
set "EMU_DEV="
set "UNAUTH_DEV="
for /f "tokens=1,2" %%A in ('adb devices 2^>nul') do (
    set "SERIAL=%%A"
    if "%%B"=="device" (
        if /i "!SERIAL:~0,9!"=="emulator-" (
            set "EMU_DEV=%%A"
        ) else (
            set /a COUNT_REAL+=1
            set "REAL_DEV=%%A"
            set "REAL_LIST=!REAL_LIST! %%A"
        )
    )
    if "%%B"=="unauthorized" set "UNAUTH_DEV=%%A"
)
exit /b 0

:GET_STATE
rem Returns the adb state of DEV in STATE (device, offline, unauthorized or empty)
set "STATE="
for /f %%S in ('adb -s %DEV% get-state 2^>nul') do set "STATE=%%S"
exit /b 0
