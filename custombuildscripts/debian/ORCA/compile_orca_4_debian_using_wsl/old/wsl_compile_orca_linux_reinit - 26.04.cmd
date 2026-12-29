@echo off
setlocal

rem ===== Please set the name of the environment =====
set WSLNAME=Ubuntu-26.04_Debian_Build
rem ===================================================

set BASEDISTRO=Ubuntu-26.04
set WSLUSER=kivy
set WSLPASS=kivy
set SCRIPTNAME=prepare_wsl.sh

rem ===== Search for the Windows script =====
set "WINSCRIPT="
echo Searching for %SCRIPTNAME% ...

rem 1. Explicit override via environment variable
if defined PREPARE_WSL_SCRIPT (
    echo [1] Environment variable PREPARE_WSL_SCRIPT is set
    call :try "%PREPARE_WSL_SCRIPT%"
) else (
    echo [1] Environment variable PREPARE_WSL_SCRIPT is not set
)

rem 2. Same folder as this batch file
echo [2] Folder of this batch file
call :try "%~dp0%SCRIPTNAME%"

rem 3. Fixed search locations (order = priority), adjust here
echo [3] Fixed search locations
for %%D in (
    "%~dp0compile_orca_4_debian_using_wsl"
    "%USERPROFILE%\Development\Orca\Development\ORCA\Master\custombuildscripts\debian\ORCA\compile_orca_4_debian_using_wsl"
    "C:\Development\Orca\Development\ORCA\Master\custombuildscripts\debian\ORCA\compile_orca_4_debian_using_wsl"
    "D:\Development\Orca\Development\ORCA\Master\custombuildscripts\debian\ORCA\compile_orca_4_debian_using_wsl"
    "C:\Development\Orca\
    "D:\Development\Orca\
) do call :try "%%~D\%SCRIPTNAME%"

if not defined WINSCRIPT (
    echo.
    echo ERROR: %SCRIPTNAME% not found in any search location
    pause
    exit /b 1
)
echo.
echo Using script: %WINSCRIPT%
echo.
rem ===================================

wsl --unregister %WSLNAME% 2>nul
if /i "%WSLNAME%"=="%BASEDISTRO%" (
    wsl --install -d %BASEDISTRO% --no-launch
) else (
    wsl --install -d %BASEDISTRO% --name %WSLNAME% --no-launch
)
if errorlevel 1 (
    echo Installation failed
    pause
    exit /b 1
)

wsl -d %WSLNAME% -u root -- bash -c "useradd -m -s /bin/bash -G sudo %WSLUSER% && echo '%WSLUSER%:%WSLPASS%' | chpasswd && echo '%WSLUSER% ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/%WSLUSER% && printf '[user]\ndefault=%WSLUSER%\n' >> /etc/wsl.conf"
if errorlevel 1 (
    echo Create user failed
    pause
    exit /b 1
)
wsl --terminate %WSLNAME%

rem Convert the Windows path to a WSL path (the distro exists now)
set "SCRIPT="
for /f "usebackq delims=" %%P in (`wsl -d %WSLNAME% -- wslpath -a -u "%WINSCRIPT%"`) do set "SCRIPT=%%P"
if not defined SCRIPT (
    echo Path conversion failed
    pause
    exit /b 1
)
set "SCRIPTDIR="
for /f "usebackq delims=" %%P in (`wsl -d %WSLNAME% -- dirname "%SCRIPT%"`) do set "SCRIPTDIR=%%P"

echo WSL script path : %SCRIPT%
echo WSL source dir  : %SCRIPTDIR%
echo.

wsl -d %WSLNAME% -u %WSLUSER% --cd ~ -- bash -c "cp '%SCRIPT%' ~/prepare_wsl.sh && sed -i 's/\r$//' ~/prepare_wsl.sh && chmod +x ~/prepare_wsl.sh && ~/prepare_wsl.sh '%SCRIPTDIR%'"

pause
endlocal
exit /b 0


rem ===== Subroutine: check one candidate path =====
:try
rem Skip if a script was already found
if defined WINSCRIPT goto :eof
if exist "%~1" goto :try_found
echo     [not found] %~1
goto :eof
:try_found
echo     [FOUND]     %~1
set "WINSCRIPT=%~1"
goto :eof