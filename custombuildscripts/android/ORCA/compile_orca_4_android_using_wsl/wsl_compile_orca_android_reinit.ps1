#Requires -Version 5.1
# wsl_compile_orca_android_reint_26.04.ps1
# Compile the ORCA Android target on a Windows host using WSL.
# Runs in Windows PowerShell 5.1 and in PowerShell 7 (no 7-only features are used).

# Name of the UBUNTU session, as we can/will use multiple sessions for build
$WSL_NAME="Ubuntu-26.04_Android_Build"
# Name of the UBUNTU Version to use
$BASEDISTRO="Ubuntu-26.04"
# Build target, used for messages, and the .nfo file which marks its build script folder
$BUILD_TARGET="Android"
$PROJECT_NFO="ORCA_BUILDSCRIPTS_ANDROID.nfo"
# this script folder, as other script parts can be here
$CALLEDBY=$PSScriptRoot
# The is the name of the script, which will be injected to wsl and called on first start of wsl
$WSL_SCRIPTNAME="prepare_wsl.sh"
# the command, which should be set in the WSL History
$WSL_BUILDSCRIPT="compile_ORCA_4android.sh"
$WSL_HISTORY="./${WSL_BUILDSCRIPT}"

$locations = @((Join-Path $PSScriptRoot '..\..\..\shared_windows_funcs'), $PSScriptRoot, (Join-Path $PSScriptRoot '..\shared_windows_funcs') , (Join-Path $PSScriptRoot '..\..\shared_windows_funcs') , $env:SHARED_BUILDSCRIPTS_DIR) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
function FIND_INCLUDE_FILE
{
    param([Parameter(Mandatory)][string]$FileName,[Parameter(Mandatory)][string[]]$Locations)
    foreach ($location in $Locations)
    {
        if ([string]::IsNullOrWhiteSpace($location)) { continue }
        $candidate = Join-Path -Path $location -ChildPath $FileName
        if (Test-Path -LiteralPath $candidate -PathType Leaf)
        {
            return [System.IO.Path]::GetFullPath($candidate)
        }
        Write-Host "[ Info ] Include script not found in: ${location} -> $([System.IO.Path]::GetFullPath($location))"
    }
    return ''
}

$WSL_HELPER="wsl_helper.ps1"
$includeFile = FIND_INCLUDE_FILE -FileName "$WSL_HELPER" -Locations $locations
if ([string]::IsNullOrEmpty($includeFile))
{
    Write-Host "[ Error ] $WSL_HELPER not found in any location, aborting." -ForegroundColor Red
    exit 1
}

Write-Host "[ Info ] Including: ${includeFile}"
. $includeFile
