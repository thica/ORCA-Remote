@echo off
setlocal EnableExtensions
rem Saves a snapshot of the ORCA test emulator (starts the emulator if required)
rem Always uses the emulator, even if a real device is connected
rem Usage: orca_emu_createsnapshot.cmd [snapshot_name]   (default: fresh_install)
rem Typical use: install ORCA, do NOT start it, then save the snapshot

set "SNAPSHOT=%~1"
if "%SNAPSHOT%"=="" set "SNAPSHOT=fresh_install"
set "OUT_FILE=%TEMP%\orca_emu_snapshot.txt"

call "%~dp0orca_connect.cmd" emulator || exit /b 1

echo [Info] Saving snapshot "%SNAPSHOT%" on %CFG_DEVICE%
adb -s %CFG_DEVICE% emu avd snapshot save %SNAPSHOT% > "%OUT_FILE%" 2>&1
findstr /b /c:"OK" "%OUT_FILE%" >nul || (
    echo [Error] Saving snapshot "%SNAPSHOT%" failed:
    type "%OUT_FILE%"
    exit /b 1
)

echo [OK] Snapshot "%SNAPSHOT%" saved, available snapshots:
adb -s %CFG_DEVICE% emu avd snapshot list
exit /b 0
