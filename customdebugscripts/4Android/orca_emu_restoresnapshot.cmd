@echo off
setlocal EnableExtensions
rem Restores a snapshot of the ORCA test emulator (starts the emulator if required)
rem Always uses the emulator, even if a real device is connected
rem Usage: orca_emu_restoresnapshot.cmd [snapshot_name]   (default: fresh_install)

set "SNAPSHOT=%~1"
if "%SNAPSHOT%"=="" set "SNAPSHOT=fresh_install"
set "OUT_FILE=%TEMP%\orca_emu_snapshot.txt"

call "%~dp0orca_connect.cmd" emulator || exit /b 1

echo [Info] Loading snapshot "%SNAPSHOT%" on %CFG_DEVICE%
adb -s %CFG_DEVICE% emu avd snapshot load %SNAPSHOT% > "%OUT_FILE%" 2>&1
findstr /b /c:"OK" "%OUT_FILE%" >nul || (
    echo [Error] Loading snapshot "%SNAPSHOT%" failed:
    type "%OUT_FILE%"
    echo         Available snapshots:
    adb -s %CFG_DEVICE% emu avd snapshot list
    exit /b 1
)

rem The app state on the device is reset, so the next orca_push has to push all files again
set "STAMP_ID=%CFG_DEVICE::=_%"
if exist "%~dp0orca_push_%STAMP_ID%.stamp" del "%~dp0orca_push_%STAMP_ID%.stamp"

rem The adb connection may drop briefly while the snapshot is restored
adb -s %CFG_DEVICE% wait-for-device
echo [OK] Snapshot "%SNAPSHOT%" restored
exit /b 0
