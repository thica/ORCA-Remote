@echo off
setlocal EnableExtensions EnableDelayedExpansion
rem Shuts down all running Android emulators cleanly (the quick boot state is saved)
rem Usage: stop_emulator.cmd [timeout_seconds]   (default: 60)

set "STOP_TIMEOUT=%~1"
if "%STOP_TIMEOUT%"=="" set "STOP_TIMEOUT=60"

adb start-server >nul 2>&1

rem Send the kill command to every emulator adb knows about (also 'offline' ones)
set "FOUND="
for /f "tokens=1" %%A in ('adb devices 2^>nul') do (
    set "SERIAL=%%A"
    if /i "!SERIAL:~0,9!"=="emulator-" (
        set "FOUND=1"
        echo [Info] Shutting down %%A
        adb -s %%A emu kill >nul 2>&1
    )
)
if not defined FOUND (
    echo [OK] No emulator running
    exit /b 0
)

rem Wait until all emulators are gone (saving the state can take a few seconds)
set /a WAITED=0
:WAIT_STOP
set "LEFT="
for /f "tokens=1" %%A in ('adb devices 2^>nul') do (
    set "SERIAL=%%A"
    if /i "!SERIAL:~0,9!"=="emulator-" set "LEFT=!LEFT! %%A"
)
if not defined LEFT (
    echo [OK] All emulators stopped
    exit /b 0
)
if %WAITED% geq %STOP_TIMEOUT% (
    echo [Error] Still running after %STOP_TIMEOUT% seconds:%LEFT%
    echo         Close the emulator window, or as last resort end qemu-system-x86_64.exe in the task manager
    echo         and run: adb kill-server
    exit /b 1
)
timeout /t 2 /nobreak >nul
set /a WAITED+=2
goto :WAIT_STOP
