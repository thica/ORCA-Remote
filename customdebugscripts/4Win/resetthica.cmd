@echo off
setlocal EnableExtensions
rem Resets the runtime data of a definition inside the ORCA sources (default: thica)
rem   - files in <src>\tmp and C:\tmp\OrcaSrcTmp (files only, sub folders are kept)
rem   - <src>\definitions\<definition>\definition.ini
rem   - <src>\definitions\<definition>\interfacesettings
rem Usage: resetthica.cmd [definition_name]
rem Location of this script: <Master>\customdebugscripts\4Win

set "DEFINITION=%~1"
if "%DEFINITION%"=="" set "DEFINITION=thica"

set "SRC_DIR=%~dp0..\..\src"
set "SRC_TMP_DIR=C:\tmp\OrcaSrcTmp"
set "DEF_DIR=%SRC_DIR%\definitions\%DEFINITION%"

if not exist "%SRC_DIR%\actions\actionsfallback.xml" (
    echo [Error] ORCA sources not found: %SRC_DIR%
    exit /b 1
)
if not exist "%DEF_DIR%\" (
    echo [Error] Definition not found: %DEF_DIR%
    exit /b 1
)

call :CLEAR_FILES "%SRC_DIR%\tmp"
call :CLEAR_FILES "%SRC_TMP_DIR%"

if exist "%DEF_DIR%\definition.ini" (
    echo [Info] Removing %DEF_DIR%\definition.ini
    del /q "%DEF_DIR%\definition.ini"
)
if exist "%DEF_DIR%\interfacesettings\" (
    echo [Info] Removing %DEF_DIR%\interfacesettings
    rmdir /s /q "%DEF_DIR%\interfacesettings"
)

if exist "%DEF_DIR%\definition.ini" goto :IN_USE
if exist "%DEF_DIR%\interfacesettings\" goto :IN_USE
echo [OK] Definition %DEFINITION% reset done
exit /b 0

:IN_USE
echo [Error] Could not remove all files, is ORCA still running?
exit /b 1

:CLEAR_FILES
rem Deletes all files in a folder (not the sub folders), ignores missing folders
if exist "%~1\" (
    echo [Info] Clearing %~1
    del /q "%~1\*.*" 2>nul
)
exit /b 0
