# ============================================================================
# findfolder.ps1 - FINDFOLDER: search a file and remember the folder it was found in
# (PowerShell port of findfolder.sh)
#
# Like in the bash version the output depends on the variable INITSHARED:
#   - INITSHARED is set (buildfuncs_common.ps1 is loaded): output via the ECHO_* functions
#   - INITSHARED is not set: plain output with Write-Host
#
# Usage:
#   FINDFOLDER 'compile_ORCA_4android.ps1' 'ORCA_SCRIPTS_DIR' 'ORCA build scripts'
#   FINDFOLDER 'ORCA.spec' 'ORCA_SPEC_DIR' 'ORCA spec' -SearchFolders 'D:\Dev','E:\Projects'
#   $dir = FINDFOLDER 'x.txt' 'X_DIR' 'X' -PassThru
# ============================================================================

# Equivalent of the bash test [ -z "${INITSHARED+x}" ]: true if the variable is SET
# (its value does not matter), which means the shared functions are available
function FINDFOLDER_SHARED_LOADED {
    return [bool](Get-Variable -Name INITSHARED -Scope Global -ErrorAction SilentlyContinue)
}

# Sets the result variable (script scope) and exports it as environment variable
function FINDFOLDER_SET {
    param([string]$Name, [string]$Value)

    Set-Variable -Name $Name -Value $Value -Scope Global
    [System.Environment]::SetEnvironmentVariable($Name, $Value, 'Process')
}

function FINDFOLDER {
    # $SearchFile    = File to search for (wildcards are allowed), e.g. 'ORCA.spec'
    # $VarName       = Name of the variable to set with the found folder
    #                  (set in the script scope and as environment variable)
    # $MsgText       = Screen text
    # $SearchFolders = Folders to search (optional)
    # -PassThru      = Also return the found folder
    param(
        [Parameter(Mandatory)][string]$SearchFile,
        [Parameter(Mandatory)][string]$VarName,
        [string]$MsgText,
        [string[]]$SearchFolders = @(),
        [switch]$PassThru
    )

    $shared = FINDFOLDER_SHARED_LOADED

    # Default search locations (the equivalent of /mnt/c/..., $HOME, /media and /mnt)
    if (-not $SearchFolders -or $SearchFolders.Count -eq 0) {
        $fixedDrives = @([System.IO.DriveInfo]::GetDrives() | Where-Object { $_.DriveType -eq 'Fixed' -and $_.IsReady })
        $list = New-Object System.Collections.Generic.List[string]

        # 1. <drive>:\Development\Orca\Development on every fixed drive
        foreach ($drive in $fixedDrives) {
            $dev = Join-Path $drive.Name 'Development\Orca\Development'
            if (Test-Path -LiteralPath $dev -PathType Container) { $list.Add($dev) }
        }
        # 2. The home folder
        $list.Add($HOME)
        # 3. The roots of all other fixed drives (can be slow, the result is cached)
        foreach ($drive in $fixedDrives) {
            if ($drive.Name.TrimEnd('\') -ne $env:SystemDrive) { $list.Add($drive.Name) }
        }
        $SearchFolders = @($list | Select-Object -Unique)
    }

    if (-not $shared) {
        Write-Host "[ Info ] Searching $MsgText at $($SearchFolders -join ' ')"
    }

    # Cache file in the home folder
    $safeName  = $SearchFile -replace '[\\/:*?"<>|]', '_'
    $cacheFile = Join-Path $HOME "cached_${VarName}_${safeName}"
    $utf8      = New-Object System.Text.UTF8Encoding($false)

    if (Test-Path -LiteralPath $cacheFile -PathType Leaf) {
        $cached = ([System.IO.File]::ReadAllText($cacheFile, $utf8)).Trim()
        if ($cached -and (Test-Path -LiteralPath $cached -PathType Container)) {
            FINDFOLDER_SET $VarName $cached
            if ($shared) { ECHO_OK "Found $MsgText at $cached (cached)" }
            else         { Write-Host "[ Info ] Found $MsgText at $cached (cached)" }
            if ($PassThru) { return $cached }
            return
        }
        # The cached folder does not exist anymore, search again
        Remove-Item -LiteralPath $cacheFile -Force -ErrorAction SilentlyContinue
    }

    foreach ($folder in $SearchFolders) {
        if ($shared) { ECHO_INFO "Searching $SearchFile at $folder" -NoLf }
        else         { Write-Host "[ Info ] Searching $SearchFile at $folder" }

        if (-not (Test-Path -LiteralPath $folder -PathType Container)) { continue }

        $found = Get-ChildItem -LiteralPath $folder -Recurse -File -Filter $SearchFile -ErrorAction SilentlyContinue |
            Select-Object -First 1

        if ($found) {
            $path = $found.DirectoryName
            FINDFOLDER_SET $VarName $path
            if ($shared) { ECHO_OK "Found $MsgText at $path" }
            else         { Write-Host "[ Info ] Found $MsgText at $path" }
            [System.IO.File]::WriteAllText($cacheFile, $path, $utf8)
            if ($PassThru) { return $path }
            return
        }
    }

    $msg = "No Folder found for $MsgText in $($SearchFolders -join ' '), aborting!"
    if ($shared) { ECHO_ERROR $msg }
    else         { Write-Host "[Error] $msg" }
    throw $msg
}
