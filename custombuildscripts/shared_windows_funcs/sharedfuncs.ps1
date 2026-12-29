# ============================================================================
# buildfuncs_common.ps1 - helper functions for the Windows build scripts
# (PowerShell port of the Linux bash helper library)
#
# Usage: dot-source it from the main build script (the equivalent of "source"):
#   . "$PSScriptRoot\buildfuncs_common.ps1"
#
# Notes:
#   - Works with Windows PowerShell 5.1 and PowerShell 7 (7 is recommended).
#   - Fatal errors (the bash "exit 1") are thrown as exceptions. An uncaught
#     exception stops the main script with exit code 1.
#   - Optional variables to set BEFORE dot-sourcing (or any time before use):
#       $LOGFILE, $BUILD_HOME, $PYTHON_EXE, $SECRETSDIR
#   - Library state lives in the script scope of the main script.
# ============================================================================

# ---------- Defaults ----------
# Marker for other scripts (e.g. findfolder.ps1): the shared functions are available
$global:INITSHARED = 1
if (-not $global:BUILD_HOME) { $global:BUILD_HOME = $HOME }
if (-not $global:PYTHON_EXE) { $global:PYTHON_EXE = 'python' }
$global:ECHO_SUFFIX      = ''
$global:ACTIVE_PYTHON    = $null
$global:PATH_BEFORE_VENV = $null

# ---------- Colors (only if the terminal supports ANSI, honors NO_COLOR) ----------
$global:USE_VT = $false
try { $global:USE_VT = [bool]$Host.UI.SupportsVirtualTerminal } catch { }
if ([Console]::IsOutputRedirected -or $env:NO_COLOR) { $global:USE_VT = $false }
# FORCE_COLOR=1: colors also for redirected output, e.g. the PyCharm console (which shows ANSI colors)
if ($env:FORCE_COLOR -and -not $env:NO_COLOR) { $global:USE_VT = $true }

$ESC = [char]27
if ($global:USE_VT) {
    $global:red         = "${ESC}[1;31m"
    $global:grn         = "${ESC}[1;32m"
    $global:yel         = "${ESC}[1;33m"
    $global:blu         = "${ESC}[1;34m"
    $global:mag         = "${ESC}[1;35m"
    $global:cyn         = "${ESC}[1;36m"
    $global:ora         = "${ESC}[1;43m"
    $global:end         = "${ESC}[0m"
    $global:grey_italic = "${ESC}[3;97;48;2;152;152;152m"
    # Cursor to column 55 (version column), and carriage return + clear to end of line
    # (carriage return instead of ESC[1G: the PyCharm console does not support ESC[1G)
    $global:posversion  = "${ESC}[55G"
    $global:sameline    = "`r${ESC}[0K"
}
else {
    $global:red = $global:grn = $global:yel = $global:blu = $global:mag = ''
    $global:cyn = $global:ora = $global:end = $global:grey_italic = ''
    $global:posversion = '  '
    $global:sameline   = ''
}

# ---------- Logging and output ----------
function GET_LOGFILE_FULLPATH {
    if (-not $global:LOGFILE) { return $null }
    # .NET uses another current directory than PowerShell, so resolve the path first
    return $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($global:LOGFILE)
}

function WRITE_LOG {
    param([string]$Text)
    $full = GET_LOGFILE_FULLPATH
    if (-not $full) { return }
    try {
        [System.IO.File]::AppendAllText($full, $Text + [Environment]::NewLine, (New-Object System.Text.UTF8Encoding($false)))
    }
    catch { }
}

function ECHO_SUB {
    param(
        [string]$Type,
        [string]$Text,
        [switch]$NoLf,
        [switch]$Silent
    )

    $textColor = ''
    switch ($Type.ToUpper()) {
        { $_ -in 'WARNING', 'WARN' } { $typeColor = "[$($global:ora) Warn $($global:end)]"; $typePlain = '[ Warn ]' }
        { $_ -in 'ERROR', 'ERR' }    { $typeColor = "[$($global:red)Error $($global:end)]"; $typePlain = '[Error]' }
        { $_ -in 'PROGRESS', 'PRO' } { $typeColor = "[$($global:blu) Wait $($global:end)]"; $typePlain = '[ Wait ]' }
        { $_ -in 'TITLE', 'TIT' }    { $typeColor = "[$($global:mag) NEXT $($global:end)]"; $typePlain = '[ Next ]'; $textColor = $global:mag }
        'OK'                         { $typeColor = "[$($global:grn)  OK  $($global:end)]"; $typePlain = '[  OK  ]' }
        default                      { $typeColor = "[$($global:yel) Info $($global:end)]"; $typePlain = '[ Info ]' }
    }

    if (-not $Silent) {
        $line = "$($global:sameline)$($global:ECHO_SUFFIX)$typeColor $textColor$Text$($global:end)"
        # Without ANSI support the line cannot be overwritten, so always end it
        if ($NoLf -and $global:USE_VT) { Write-Host $line -NoNewline } else { Write-Host $line }
    }

    WRITE_LOG "$($global:ECHO_SUFFIX)$typePlain $Text "
}

function ECHO_INFO     { param([string]$Text, [switch]$NoLf, [switch]$Silent) ECHO_SUB 'INFO'     $Text -NoLf:$NoLf -Silent:$Silent }
function ECHO_WARNING  { param([string]$Text, [switch]$NoLf, [switch]$Silent) ECHO_SUB 'WARN'     $Text -NoLf:$NoLf -Silent:$Silent }
function ECHO_ERROR    { param([string]$Text, [switch]$NoLf, [switch]$Silent) ECHO_SUB 'ERROR'    $Text -NoLf:$NoLf -Silent:$Silent }
function ECHO_SILENT   { param([string]$Text, [switch]$NoLf)                  ECHO_SUB 'INFO'     $Text -NoLf:$NoLf -Silent }
function ECHO_OK       { param([string]$Text, [switch]$NoLf, [switch]$Silent) ECHO_SUB 'OK'       $Text -NoLf:$NoLf -Silent:$Silent }
function ECHO_PROGRESS { param([string]$Text, [switch]$NoLf, [switch]$Silent) ECHO_SUB 'PROGRESS' $Text -NoLf:$NoLf -Silent:$Silent }
function ECHO_TITLE    { param([string]$Text, [switch]$NoLf, [switch]$Silent) ECHO_SUB 'TITLE'    $Text -NoLf:$NoLf -Silent:$Silent }

# Print an error and stop the build (the bash "ECHO_ERROR ...; exit 1")
function ECHO_FATAL {
    param([string]$Text)
    ECHO_ERROR $Text
    throw $Text
}

# ---------- Running external commands ----------
# Runs a program, writes its output to the logfile (and to the console with -ShowOutput)
# and returns the exit code of the program.

function TEST_EXITCODE_MATCH {
    param(
        [Parameter(Mandatory)][int]$Code,
        [Parameter(Mandatory)][string]$Spec
    )

    # Allowed: 0, -1, 5, =5, ==5, !=0, >8, >=8, <2, <=2
    if ($Spec.Trim() -notmatch '^(>=|<=|!=|==|>|<|=)?\s*(-?\d+)$') {
        throw "Invalid SuccessCode specification: '$Spec'"
    }
    $op  = $Matches[1]
    $val = [int]$Matches[2]

    switch ($op) {
        '>'  { return $Code -gt $val }
        '>=' { return $Code -ge $val }
        '<'  { return $Code -lt $val }
        '<=' { return $Code -le $val }
        '!=' { return $Code -ne $val }
        default { return $Code -eq $val }   # '', '=' and '=='
    }
}
function GET_ENV_VAR {
    param(
        [Parameter(Mandatory)][string]$Name
    )

    $value = [System.Environment]::GetEnvironmentVariable($Name)
    if ($null -eq $value) {
        return ''
    }
    return $value
}

function RUN_COMMAND {
    param(
        [Parameter(Mandatory)][string]$FilePath,
        [string[]]$Arguments = @(),
        [switch]$ShowOutput,
        [string]$ErrorMessage,
        [switch]$TerminateOnFailure,
        [string[]]$SuccessCode = @('0'),   # e.g. 0 | 0,1 | '>8' | '<2' | '>=8','0'
        [ref]$Output,                      # optional: receives the program output
        [switch]$Passthrough               # run attached to the console: no capture, no PowerShell log, no -Output
    )

    # Native programs writing to stderr must not abort the script
    $ErrorActionPreference = 'Continue'

    WRITE_LOG "Execute: $FilePath $($Arguments -join ' ')"

    $writer = $null
    if (-not $Passthrough) {
        $full = GET_LOGFILE_FULLPATH
        if ($full) {
            $stream = [System.IO.File]::Open($full, [System.IO.FileMode]::Append, [System.IO.FileAccess]::Write, [System.IO.FileShare]::ReadWrite)
            $writer = New-Object System.IO.StreamWriter($stream, (New-Object System.Text.UTF8Encoding($false)))
            $writer.AutoFlush = $true
        }
    }

    $captured   = New-Object System.Collections.Generic.List[string]
    $exitCode   = $null
    $startError = $null
    $global:LASTEXITCODE = $null           # do not reuse a stale value

    try {
        if ($Passthrough) {
            # Quote each argument for the Windows command line
            $argString = ($Arguments | ForEach-Object {
                if ($_ -match '[\s"]') { '"' + ($_ -replace '"', '\"') + '"' } else { $_ }
            }) -join ' '

            $proc = Start-Process -FilePath $FilePath -ArgumentList $argString -NoNewWindow -Wait -PassThru
            $exitCode = $proc.ExitCode
        }
        else {
            & $FilePath @Arguments 2>&1 | ForEach-Object {
                $line = "$_"
                $captured.Add($line)
                if ($writer)     { $writer.WriteLine($line) }
                if ($ShowOutput) { Write-Host $line }
            }
            $exitCode = $LASTEXITCODE
        }
    }
    catch {
        # e.g. program not found / cannot be started
        $startError = $_.Exception.Message
    }
    finally {
        if ($writer) { $writer.Dispose() }
    }

    if ($Output) { $Output.Value = ($captured -join "`n").Trim() }

    # Check success: at least one SuccessCode entry must match
    $success = $false
    if ($null -ne $exitCode -and -not $startError) {
        foreach ($spec in $SuccessCode) {
            if (TEST_EXITCODE_MATCH -Code ([int]$exitCode) -Spec $spec) {
                $success = $true
                break
            }
        }
    }

    if (-not $success) {
        if ([string]::IsNullOrEmpty($ErrorMessage)) {
            $ErrorMessage = "Error running external command ${FilePath}: Errorcode: ${exitCode}"
        }
        if ($startError) { $ErrorMessage += " ($startError)" }

        WRITE_LOG $ErrorMessage
        Write-Host $ErrorMessage -ForegroundColor Red

        if ($TerminateOnFailure) {
            $code = if ($null -ne $exitCode -and $exitCode -ne 0) { [int]$exitCode } else { 1 }
            exit $code
        }
    }

    return $exitCode
}

# ---------- Paths and folders ----------
function SET_RELATIVE_PATHES {
    # $BuildDir    = Path where the compilation should be done
    # $ProjectName = The name of the project (e.g. ORCA_WINDOWS)
    # $Sources     = The name of the target (e.g. ORCA)
    param(
        [string]$BuildDir,
        [string]$ProjectName,
        [string]$Sources
    )

    $global:BUILDROOTDIR = Join-Path $global:BUILD_HOME "${ProjectName}_${BuildDir}"
    $global:SOURCEDIR    = Join-Path $global:BUILD_HOME "${Sources}_COPY_OF_SOURCES"
    $global:TARGETDIR    = Join-Path $global:BUILD_HOME "${ProjectName}_PREPARED_BUILDSOURCES"
    $global:BUILDDIR     = Join-Path $global:BUILDROOTDIR 'builddest'
    CREATE_FOLDER $BUILDROOTDIR
    CREATE_FOLDER $SOURCEDIR
    CREATE_FOLDER $TARGETDIR
    CREATE_FOLDER $global:BUILDDIR
    $global:PYTHON_VENVDIR = Join-Path $BUILDROOTDIR 'python_venv'
}

function CHECK_FIRSTRUN {
    param([string]$Folder)
    if (Test-Path -LiteralPath $Folder -PathType Container) {
        ECHO_INFO 'Reusing existing build'
        $global:FROMSCRATCH = 0
    }
    else {
        ECHO_INFO 'Building from scratch'
        $global:FROMSCRATCH = 1
    }
}

function CREATE_FOLDER {
    param([string]$Folder, [switch]$Silent)

    ECHO_PROGRESS "Create Folder $Folder ....." -NoLf -Silent:$Silent
    if (-not (Test-Path -LiteralPath $Folder -PathType Container)) {
        try { New-Item -ItemType Directory -Path $Folder -Force | Out-Null }
        catch { WRITE_LOG "$_" }
    }

    if (Test-Path -LiteralPath $Folder -PathType Container) {
        ECHO_OK "Created Folder $Folder" -Silent:$Silent
    }
    else {
        ECHO_FATAL "Create Folder $Folder"
    }
}

function REMOVE_FOLDER {
    param([string]$Folder, [switch]$Silent)

    ECHO_INFO "Remove Folder $Folder ....." -NoLf -Silent:$Silent
    if (Test-Path -LiteralPath $Folder -PathType Container) {
        try { Remove-Item -LiteralPath $Folder -Recurse -Force -ErrorAction Stop }
        catch { WRITE_LOG "$_" }
    }

    if (-not (Test-Path -LiteralPath $Folder)) {
        ECHO_OK "Removed Folder $Folder" -Silent:$Silent
    }
    else {
        ECHO_FATAL "Remove Folder $Folder"
    }
}

# ---------- Files ----------
# Returns $true on success and $false on failure (like "return 1" in the bash version)
function        COPY_FILE {
    param([string]$SourceFile, [string]$DestFile, [string]$MsgText, [switch]$Silent)

    if ($MsgText) { ECHO_INFO $MsgText }
    ECHO_PROGRESS "Copy File $SourceFile to $DestFile ....." -NoLf -Silent:$Silent

    if (-not (Test-Path -LiteralPath $SourceFile -PathType Leaf)) {
        ECHO_ERROR "No Source File $SourceFile"
        return $false
    }

    try { Copy-Item -LiteralPath $SourceFile -Destination $DestFile -Force -ErrorAction Stop }
    catch { WRITE_LOG "$_" }

    # The destination may be a folder
    $target = $DestFile
    if (Test-Path -LiteralPath $DestFile -PathType Container) {
        $target = Join-Path $DestFile (Split-Path $SourceFile -Leaf)
    }
    if (-not (Test-Path -LiteralPath $target -PathType Leaf)) {
        ECHO_ERROR "No Destination File $DestFile"
        return $false
    }

    ECHO_OK "File $SourceFile copied to $DestFile" -Silent:$Silent
    return $true
}

function DELETE_FILE {
    param([string]$File, [string]$MsgText)

    if ($MsgText) { ECHO_INFO $MsgText }
    if (Test-Path -LiteralPath $File -PathType Leaf) {
        Remove-Item -LiteralPath $File -Force -ErrorAction SilentlyContinue
    }
}

# Copies a folder recursively with robocopy (no deletion in the destination).
# $CopyFlags are additional robocopy flags, e.g. -CopyFlags '/XD','.git','__pycache__'
# Returns $true on success and $false if the source is missing.
function COPY_FOLDER {
    param(
        [string]$SourceFolder,
        [string]$DestFolder,
        [string[]]$CopyFlags = @(),
        [string]$MsgText,
        [switch]$Silent
    )

    if ($MsgText) { ECHO_INFO $MsgText }
    ECHO_PROGRESS "Copy Folder $SourceFolder to $DestFolder ....." -NoLf -Silent:$Silent

    if (-not (Test-Path -LiteralPath $SourceFolder -PathType Container)) {
        ECHO_ERROR "No Source Folder $SourceFolder"
        return $false
    }

    # A trailing backslash would escape the closing quote of the robocopy argument
    $src = $SourceFolder.TrimEnd('\', '/')
    $dst = $DestFolder.TrimEnd('\', '/')

    $rc = RUN_COMMAND 'robocopy' (@($src, $dst, '/E') + $CopyFlags)
    # robocopy returns 0-7 on success and 8 or higher on errors
    if ($rc -ge 8) { ECHO_FATAL "Copy Folder $SourceFolder to $DestFolder" }

    ECHO_OK "Folder $SourceFolder copied to $DestFolder" -Silent:$Silent
    return $true
}

# Removes files from a folder tree, $Files are wildcard patterns, e.g. '*.exe','*.zip'
function DELETEOLDBUILDS {
    param([string]$Folder, [string[]]$Files)

    ECHO_OK "Remove any old Build from $Folder ($($Files -join ' '))"
    if (-not (Test-Path -LiteralPath $Folder -PathType Container)) { return }
    foreach ($pattern in $Files) {
        Get-ChildItem -LiteralPath $Folder -Recurse -File -Filter $pattern -ErrorAction SilentlyContinue |
            Remove-Item -Force -ErrorAction SilentlyContinue
    }
}

# Searches the newest build (only inside a "dist" folder, the build folder contains
# intermediate files as well) and sets $BUILD_EXE
function WINDOWS_FINDNEWBUILDS {
    param([string]$ExeName = 'ORCA.exe')

    $found = Get-ChildItem -LiteralPath $global:BUILDDIR -Recurse -File -Filter $ExeName -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -match '[\\/]dist[\\/]' } |
        Select-Object -First 1

    if ($found) {
        $global:BUILD_BIN = $found.FullName
        ECHO_INFO "Found EXE: '$($global:BUILD_BIN)'"
    }
    else {
        $global:BUILD_BIN = $null
        ECHO_WARNING 'No $ExeName found!'
    }
}

# ---------- Python ----------
function GET_PYTHON {
    if ($global:ACTIVE_PYTHON) { return $global:ACTIVE_PYTHON }
    return $global:PYTHON_EXE
}

function PYTHON_INSTALL_VENV {
    param([string]$VenvDir)

    if (-not $VenvDir) { $VenvDir = $global:PYTHON_VENVDIR }

    if (-not (Test-Path -LiteralPath $VenvDir -PathType Container)) {
        ECHO_PROGRESS "Create Python venv ($VenvDir) ....." -NoLf
        $rc = RUN_COMMAND $global:PYTHON_EXE @('-m', 'venv', $VenvDir)
        if ($rc -eq 0) { ECHO_OK "Created Python venv ($VenvDir)" }
        else           { ECHO_FATAL "Create Python venv ($VenvDir)" }
    }
    else {
        ECHO_OK "Reusing Python venv ($VenvDir) ....."
    }
}

# Activates the venv for this PowerShell session (PATH and VIRTUAL_ENV)
function PYTHON_ACTIVATE_VENV {
    param([string]$VenvDir)

    if (-not $VenvDir) { $VenvDir = $global:PYTHON_VENVDIR }

    ECHO_PROGRESS "Activate Python venv ($VenvDir)" -NoLf
    $scriptsDir = Join-Path $VenvDir 'Scripts'
    $py = Join-Path $scriptsDir 'python.exe'
    if (-not (Test-Path -LiteralPath $py -PathType Leaf)) {
        ECHO_FATAL "Activate Python venv ($VenvDir)"
    }

    if (-not $global:PATH_BEFORE_VENV) { $global:PATH_BEFORE_VENV = $env:PATH }
    $env:VIRTUAL_ENV = $VenvDir
    $env:PATH = $scriptsDir + [System.IO.Path]::PathSeparator + $global:PATH_BEFORE_VENV
    $global:ACTIVE_PYTHON = $py
    ECHO_OK "Activate Python venv ($VenvDir)"
}

function PYTHON_DEACTIVATE_VENV {
    ECHO_INFO 'Deactivate Python venv' -NoLf
    if ($global:PATH_BEFORE_VENV) { $env:PATH = $global:PATH_BEFORE_VENV }
    $global:PATH_BEFORE_VENV = $null
    $global:ACTIVE_PYTHON = $null
    Remove-Item Env:VIRTUAL_ENV -ErrorAction SilentlyContinue
    ECHO_OK 'Deactivate Python venv'
}

# $Version is a version specifier, e.g. '==1.2.3'; $PipParams are additional pip parameters
function PIP_INSTALL {
    param(
        [string]$Package,
        [string]$Version = '',
        [switch]$Silent,
        [string[]]$PipParams = @()
    )

    ECHO_PROGRESS "Installing (pip) $($PipParams -join ' ') $Package ....." -NoLf -Silent:$Silent
    $py = GET_PYTHON
    $rc = RUN_COMMAND $py (@('-m', 'pip', 'install') + $PipParams + "$Package$Version")
    if ($rc -ne 0) { ECHO_FATAL "Install (pip) $Package" }

    $pipVersion = (& $py -m pip show $Package 2>$null | Select-String -Pattern "^Version:" | Select-Object -First 1 -ExpandProperty Line)
    ECHO_OK "Installed (pip) $Package$Version $($global:posversion)$pipVersion" -Silent:$Silent
}

# Runs pyinstaller inside $BUILDDIR. The output is always logged and shown on the
# console on the first run (like "tee" in the bash version).
function RUN_PYINSTALLER {
    param([string]$SpecFile = 'windows.spec')

    ECHO_PROGRESS 'Run pyinstaller' -NoLf
    # PyInstaller imports kivy for the analysis: by default kivy takes over the python logging and opens it
    # down to TRACE, which writes some 100000 lines into the log. KIVY_LOG_MODE=PYTHON keeps the python logging untouched.
    $env:KIVY_LOG_MODE   = 'PYTHON'
    $env:KIVY_NO_FILELOG = '1'
    Push-Location $global:BUILDDIR
    try {
        $rc = RUN_COMMAND (GET_PYTHON) @('-B', '-m', 'PyInstaller', '--noconfirm', '--clean', $SpecFile) -ShowOutput:($global:FROMSCRATCH -eq 1)
    }
    finally {
        Pop-Location
    }

    if ($rc -ne 0) {
        ECHO_ERROR 'pyinstaller Failed'
        $full = GET_LOGFILE_FULLPATH
        if ($full -and (Test-Path -LiteralPath $full)) { Get-Content -LiteralPath $full -Tail 80 }
        throw 'pyinstaller Failed'
    }
    ECHO_OK 'Run pyinstaller'
}

# ---------- Log and secrets ----------
function INIT_LOGFILE {
    param([string]$MsgText, [switch]$KeepOld)

    $full = GET_LOGFILE_FULLPATH
    if ($full) {
        $dir = Split-Path $full -Parent
        if ($dir -and -not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
        if (-not $KeepOld -and (Test-Path -LiteralPath $full)) { Remove-Item -LiteralPath $full -Force }
    }
    ECHO_INFO "$MsgText, Logging to $($global:LOGFILE)"
    Set-Location $HOME
}

# Reads "$SECRETSDIR\secrets.psd1" (a PowerShell data file, e.g. @{ MYKEY = 'value' })
# and sets every entry as an environment variable. No code from the file is executed.
function READ_SECRETS {
    if (-not $global:SECRETSDIR) { return }
    $file = Join-Path $global:SECRETSDIR 'secrets.psd1'
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { return }

    ECHO_PROGRESS 'Reading Secrets' -NoLf
    try {
        $secrets = Import-PowerShellDataFile -LiteralPath $file
        foreach ($key in $secrets.Keys) {
            [System.Environment]::SetEnvironmentVariable([string]$key, [string]$secrets[$key], 'Process')
        }
        ECHO_OK "Reading Secrets from $file"
    }
    catch {
        ECHO_FATAL "Reading Secrets from $file"
    }
}

# ---------- Timer ----------
function STARTTIMER {
    $global:StartTime = Get-Date
}

function ENDTIMER {
    if (-not $global:StartTime) { return }
    $secs = [int][math]::Floor(((Get-Date) - $global:StartTime).TotalSeconds)
    $h = [int][math]::Floor($secs / 3600)
    $m = [int][math]::Floor(($secs % 3600) / 60)
    $s = $secs % 60
    $hPlur = if ($h -eq 1) { '' } else { 's' }
    $mPlur = if ($m -eq 1) { '' } else { 's' }
    $sPlur = if ($s -eq 1) { '' } else { 's' }

    if ($h -gt 0)     { $txt = "$h hour$hPlur, $m minute$mPlur, $s second$sPlur" }
    elseif ($m -gt 0) { $txt = "$m minute$mPlur, $s second$sPlur" }
    else              { $txt = "$s second$sPlur" }
    ECHO_INFO "Compile Time $txt (from $secs seconds)"
}

# ---------- System ----------
function VERIFY_INSTALLED {
    param([string]$Name)
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function IS_PROZESS_RUNNING {
    param([string]$Name)
    $procName = $Name -replace '\.exe$', ''
    return [bool](Get-Process -Name $procName -ErrorAction SilentlyContinue)
}

# ---------- Folder search (FINDFOLDER) ----------
. "$PSScriptRoot\findfolder.ps1"

# ---------- Banner (like the bash version) ----------
$global:BFC_FILE = $PSCommandPath
ECHO_INFO "$($global:grey_italic)Loading $(Split-Path $global:BFC_FILE -Leaf), Version: $((Get-Item $global:BFC_FILE).LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))$($global:end)"
