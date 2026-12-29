<#
## @echo off
## set licz=0
## setlocal
## for /f %%a in ('copy /Z "%~dpf0" nul') do @set "ASCII_13=%%a"
## for /F %%a in ('echo prompt $E ^| cmd') do @set "ESC=%%a"
## setlocal enabledelayedexpansion
#>

$global:Builddir = "BUILDDIR"
$global:SOURCES = "ORCA"
$global:PROJECT = $SOURCES+"_WINDOWS"
$global:LOGFILE = "$HOME/logfile_${PROJECT}.txt"
$global:INITSHARED = 0

# Folder for all build folders (copy of sources, prepared sources, build, venv)
# Set the environment variable ORCABUILDHOME to choose the folder, fallback is a separate folder in the Windows temp folder
if ($env:ORCABUILDHOME) { $global:BUILD_HOME = $env:ORCABUILDHOME } else { $global:BUILD_HOME = Join-Path ([System.IO.Path]::GetTempPath()) 'ORCA_BUILD' }

# relative to this script, independent of the current working directory
. "$PSScriptRoot\..\..\shared_windows_funcs\sharedfuncs.ps1"

INIT_LOGFILE "Compile $SOURCES"
STARTTIMER

ECHO_INFO "Using build folder: $global:BUILD_HOME"
# The ORCA sources are found by the marker file ORCA_MASTER.nfo (sets MASTERDIR)
FINDFOLDER "ORCA_MASTER.nfo" MASTERDIR "Orca Sources"

if (-not (Test-Path -Path "$global:MASTERDIR\src\main.py" -PathType Leaf)) {
    ECHO_ERROR "Missing link to sources `"$global:MASTERDIR\src\main.py"
    exit 1
}

CREATE_FOLDER $global:BUILD_HOME
SET_RELATIVE_PATHES "${global:Builddir}" "${global:PROJECT}" "${global:SOURCES}"

FINDFOLDER "${global:SOURCES}_SECRETS.nfo"   SECRETSDIR  "$global:SOURCES Secrets"
FINDFOLDER "${global:SOURCES}_SNAPSHOTS.nfo" SNAPSHOTDIR "$global:SOURCES Snapshots"
FINDFOLDER "${global:SOURCES}_UPLOADS.nfo"   UPLOADDIR   "$global:SOURCES Uploads"

. "$PSScriptRoot\buildfuncs_ORCA.ps1"

[System.Environment]::SetEnvironmentVariable("BUILDDIR", ${global:Builddir}, 'Process')
[System.Environment]::SetEnvironmentVariable("TARGETDIR", ${global:TARGETDIR}, 'Process')
[System.Environment]::SetEnvironmentVariable("SOURCEDIR", ${global:SOURCEDIR}, 'Process')

CHECK_FIRSTRUN "${global:BUILDDIR}\dist"

if ($global:FROMSCRATCH -eq "1")
{
    PYTHON_INSTALL_VENV
    . "$PSScriptRoot\install_pyinstaller_core.ps1"
    INSTALL_PYINSTALLER_CORE
    PYINSTALLER_ADD_PROJECTPACKAGES
}
else
{
    PYTHON_ACTIVATE_VENV ""
}

PREPARE_SOURCES

ECHO_INFO "Copy windows.spec file to target folder"
$null = COPY_FILE "$PSScriptRoot/windows.spec" "${BUILDDIR}/windows.spec"

ECHO_INFO "Delete __pychache__ folder those might confuse pyinstaller" -NoLf
cd "${TARGETDIR}"
Get-ChildItem -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
ECHO_INFO "Deleted __pychache__ folder"

cd "${BUILDDIR}"
RUN_PYINSTALLER
# DELETEOLDBUILDS ${BUILDDIR} "*.apk *.aab *.apks"
PYTHON_DEACTIVATE_VENV
WINDOWS_FINDNEWBUILDS "ORCA.exe"
PREPARE_BINARIES
ENDTIMER
ECHO_INFO "Done/Finished"
