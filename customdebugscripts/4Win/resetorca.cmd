@echo off
setlocal EnableExtensions
rem Resets the simulated ORCA installation used for debugging under PyCharm
rem   - fake installation folder (C:\tmp\ORCA) with the fallback actions and languages
rem   - temporary source folder (C:\tmp\OrcaSrcTmp)
rem   - ORCA user data folder (%APPDATA%\ORCA), otherwise ORCA keeps finding old data
rem Location of this script: <Master>\customdebugscripts\4Win

set "SRC_DIR=%~dp0..\..\src"
set "INST_DIR=C:\tmp\ORCA"
set "SRC_TMP_DIR=C:\tmp\OrcaSrcTmp"

if not exist "%SRC_DIR%\actions\actionsfallback.xml" (
    echo [Error] ORCA sources not found: %SRC_DIR%
    exit /b 1
)
rem Safety check, never delete '\ORCA' if APPDATA is not set
if not defined APPDATA (
    echo [Error] APPDATA is not set
    exit /b 1
)
set "USER_DATA_DIR=%APPDATA%\ORCA"

call :RESET_DIR "%INST_DIR%" || exit /b 1
call :RESET_DIR "%SRC_TMP_DIR%" || exit /b 1
if exist "%USER_DATA_DIR%" (
    echo [Info] Removing user data %USER_DATA_DIR%
    rmdir /s /q "%USER_DATA_DIR%"
    if exist "%USER_DATA_DIR%" (
        echo [Error] Could not remove %USER_DATA_DIR%, is ORCA still running?
        exit /b 1
    )
)

echo [Info] Creating fake installation in %INST_DIR%
mkdir "%INST_DIR%\actions"
copy /y "%SRC_DIR%\actions\actionsfallback.xml" "%INST_DIR%\actions\" >nul || exit /b 1
xcopy /s /i /q /y "%SRC_DIR%\languages" "%INST_DIR%\languages" >nul || exit /b 1

echo [OK] ORCA reset done
exit /b 0

:RESET_DIR
rem Deletes and recreates a folder
if exist "%~1" (
    echo [Info] Removing %~1
    rmdir /s /q "%~1"
    if exist "%~1" (
        echo [Error] Could not remove %~1, is a file still in use?
        exit /b 1
    )
)
mkdir "%~1"
exit /b 0
