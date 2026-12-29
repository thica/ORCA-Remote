#Requires -Version 5.1
# wsl_helper.ps1
# Shared part of the reinit scripts: compile an ORCA target (Android, Debian, ...) on a Windows host using WSL.
# The calling script sets CALLEDBY, BUILD_TARGET (e.g. Android) and PROJECT_NFO (e.g. ORCA_BUILDSCRIPTS_ANDROID.nfo).
# Runs in Windows PowerShell 5.1 and in PowerShell 7 (no 7-only features are used).

# Username within wsl
$WSL_USER="kivy"
# Password within wsl
$WSL_PASS="kivy"

if ([string]::IsNullOrEmpty($BUILD_TARGET) -or [string]::IsNullOrEmpty($PROJECT_NFO))
{
    Write-Host "[ ERROR ] BUILD_TARGET and PROJECT_NFO must be set by the calling script"
    exit 1
}

if ([string]::IsNullOrEmpty($CALLEDBY))
{
    Write-Host "[ ERROR ] CALLEDBY is not set by the calling script"
    exit 1
}

# Name and full path of the WSL_SCRIPTNAME, from windows view
$WINSCRIPT = Join-Path -Path $CALLEDBY -ChildPath $WSL_SCRIPTNAME

function FIND_SHARED_FUNCS
{
    <#
    Locate sharedfuncs.ps1 and return its absolute path (including the file name),
    or an empty string if it was not found. Every searched location is printed.

    Search order:
      0. Environment variable SHARED_BUILDSCRIPTS_WINDOWS (full path incl. file name), skips the search
      1. <script dir, N levels up>\shared_windows_funcs\sharedfuncs.ps1
      2. Current directory (not recursive)
      3. User profile (recursive)
      4. Master directory (recursive)
      5. All connected drives (recursive, network drives only with -IncludeNetworkDrives)
    #>
    param(
        [string]$FileName   = 'sharedfuncs.ps1',
        [string]$SubDirName = 'shared_windows_funcs',
        [int]$LevelsUp      = 3,
        [string]$MasterDir  = 'C:\Development\Orca\Development\ORCA\Master',
        [switch]$IncludeNetworkDrives
        
    )

    $ScriptDir=$PSScriptRoot

    # Recursive search below a root folder, returns the full path of the first hit or $null
    function SEARCH_TREE([string]$Root)
    {
        Write-Host "[ Info ] Searching recursively: ${Root}"
        if (-not (Test-Path -LiteralPath $Root -PathType Container))
        {
            Write-Host "[ Info ] Folder does not exist, skipped: ${Root}"
            return $null
        }
        $Found = Get-ChildItem -LiteralPath $Root -Filter $FileName -Recurse -File -ErrorAction SilentlyContinue |
                 Select-Object -First 1
        if ($Found) { return $Found.FullName }
        return $null
    }

    # 0. Environment variable
    $EnvName  = 'SHARED_BUILDSCRIPTS_WINDOWS'
    $EnvValue = [Environment]::GetEnvironmentVariable($EnvName)
    if ([string]::IsNullOrWhiteSpace($EnvValue))
    {
        Write-Host "[ Info ] Environment variable '${EnvName}' is not set, starting search your folders"
    }
    elseif (Test-Path -LiteralPath $EnvValue -PathType Leaf)
    {
        $FullPath = [System.IO.Path]::GetFullPath($EnvValue)
        Write-Host "[ Info ] ${EnvName} is set, using: ${FullPath}"
        return $FullPath
    }
    else
    {
        Write-Host "[Warning] Environment variable '${EnvName}' is set but the file does not exist: ${EnvValue}, starting search"
    }

    # 1. N levels above the script, in the shared sub folder
    $BaseDir = $ScriptDir
    for ($i = 0; $i -lt $LevelsUp; $i++)
    {
        $Parent = Split-Path -Parent $BaseDir
        if ([string]::IsNullOrEmpty($Parent)) { $BaseDir = $null; break }
        $BaseDir = $Parent
    }
    if ($BaseDir)
    {
        $SharedDir = [System.IO.Path]::GetFullPath((Join-Path $BaseDir $SubDirName))
        Write-Host "[ Info ] Searching ${LevelsUp} levels above the script: ${SharedDir}"
        $Candidate = Join-Path $SharedDir $FileName
        if (Test-Path -LiteralPath $Candidate -PathType Leaf)
        {
            Write-Host "[ Info ] Found: ${Candidate}"
            return $Candidate
        }
    }
    else
    {
        Write-Host "[ Info ] Cannot go ${LevelsUp} levels above the script, skipped"
    }

    # 2. Current directory (not recursive)
    $CurrentDir = (Get-Location).ProviderPath
    Write-Host "[ Info ] Searching current directory: ${CurrentDir}"
    $Candidate = Join-Path $CurrentDir $FileName
    if (Test-Path -LiteralPath $Candidate -PathType Leaf)
    {
        Write-Host "[ Info ] Found: ${Candidate}"
        return $Candidate
    }

    # 3. User profile, 4. Master directory (recursive)
    foreach ($Root in @($env:USERPROFILE, $MasterDir))
    {
        if ([string]::IsNullOrEmpty($Root)) { continue }
        $Result = SEARCH_TREE $Root
        if ($Result)
        {
            Write-Host "[ Info ] Found: ${Result}"
            return $Result
        }
    }

    # 5. All connected drives (recursive)
    foreach ($Drive in [System.IO.DriveInfo]::GetDrives())
    {
        $DriveType = [string]$Drive.DriveType
        # Check the type first: IsReady on an unreachable network drive can block for a long time
        if ($DriveType -eq 'Network' -and -not $IncludeNetworkDrives)
        {
            Write-Host "[ Info ] Skipping network drive: $($Drive.Name) (use -IncludeNetworkDrives to search it)"
            continue
        }
        if ($DriveType -notin @('Fixed', 'Removable', 'Network')) { continue }
        if (-not $Drive.IsReady)
        {
            Write-Host "[ Info ] Drive not ready, skipped: $($Drive.Name)"
            continue
        }
        $Result = SEARCH_TREE $Drive.RootDirectory.FullName
        if ($Result)
        {
            Write-Host "[ Info ] Found: ${Result}"
            return $Result
        }
    }

    ECHO_ERROR "${FileName} not found"
    exit 1
    return ''
}

function WSL_UnregisterOldContainer
{
    ECHO_INFO "Unregister old WSL-Container: $WSL_NAME"
    $rc=RUN_COMMAND "wsl" @("--unregister",$WSL_NAME) -ShowOutput:$false -SuccessCode '0','-1'
}

function WSL_CreateNewContailer
{
    ECHO_PROGRESS "Create new WSL-Container $WSL_NAME" (${BASEDISTRO})-NoLf
    $rc=RUN_COMMAND "wsl" @("--install","-d","${BASEDISTRO}","--name","$WSL_NAME","--no-launch") -ShowOutput:$false  -TerminateOnFailure -ErrorMessage "Installation of wsl container failed: ${BASEDISTRO} -> $WSL_NAME"
    ECHO_OK "Created new WSL $WSL_NAME (${BASEDISTRO})"
}

function WSL_CreateUser
{
    ECHO_PROGRESS "Creating user in WSL" -NoLf
    $bashCmd = "useradd -m -s /bin/bash -G sudo $WSL_USER && " + "echo '${WSL_USER}:${WSL_PASS}' | chpasswd && " +  "echo '$WSL_USER ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/$WSL_USER && " + "chmod 0440 /etc/sudoers.d/$WSL_USER && " +   "printf '[user]\ndefault=$WSL_USER\n' >> /etc/wsl.conf"
    $wslArgs = @("-d", $WSL_NAME,"-u", "root","--", "bash", "-c", "`"$bashCmd`"")
    $rc=RUN_COMMAND -FilePath "wsl.exe" -Arguments $wslArgs -ShowOutput:$false  -TerminateOnFailure -ErrorMessage "Installation of user in wsl container failed: ${BASEDISTRO} -> $WSL_NAME"
    ECHO_OK "Created user in WSL"
}

function WSL_Terminate
{
    ECHO_PROGRESS "Terminate WSL session" -NoLf
    $rc = RUN_COMMAND "wsl" @("--terminate", $WSL_NAME) -ShowOutput:$false -SuccessCode '0','-1'
    ECHO_OK "Terminated WSL session"
}

function WSL_CreatePathes
{
    ECHO_PROGRESS "Getting WSL Pathes" -NoLf
    $out = ''
    $rc = RUN_COMMAND "wsl" @("-d", $WSL_NAME, "--", "wslpath", "'$WINSCRIPT'") ` -Output ([ref]$out) -ShowOutput:$false `  -TerminateOnFailure -ErrorMessage "Could not get wslpath in WSL Container: $Script"
    $script:Script = $out.Trim()
    $rc = RUN_COMMAND "wsl" @("-d", $WSL_NAME, "--", "dirname", "'$Script'") ` -Output ([ref]$out) -ShowOutput:$false `  -TerminateOnFailure -ErrorMessage "Could not get dirname in WSL Container: $Script"
    $script:ScriptDir = $out.Trim()

    RESOLVE_WSL_PATH_VAR -EnvVarWin 'MASTERDIR_WIN' -WslVarName 'MASTERDIR' -NfoFile 'ORCA_MASTER.nfo' -Description 'Orca Sources'
    RESOLVE_WSL_PATH_VAR -EnvVarWin 'PROJECT_BUILDSCRIPTS_WIN' -WslVarName 'PROJECT_BUILDSCRIPTS' -NfoFile $PROJECT_NFO -Description "Orca Build Scripts ${BUILD_TARGET}"
    RESOLVE_WSL_PATH_VAR -EnvVarWin 'SHARED_BUILDSCRIPTS_LINUX_WIN' -WslVarName 'SHARED_BUILDSCRIPTS_LINUX' -NfoFile 'SHARED_BUILDSCRIPTS_LINUX.nfo' -Description 'Shared Build Scripts LINUX'
    ECHO_OK "Got WSL Pathes"
    # ECHO_INFO "WSL script path : $script:Script"
    # ECHO_INFO "WSL source dir  : $script:ScriptDir"
    # ECHO_INFO "WSL MASTER dir  : $script:MASTERDIR"
}

function WSL_RunWithScript
{
    ECHO_PROGRESS "Run $WSL_SCRIPTNAME in WSL" -NoLf

    # One bash call: load env file (if present), copy script, strip CRLF, make executable, run
    $bashCmd = "if [ -f ~/.wsl_build_env ]; then . ~/.wsl_build_env; fi && " +
               "cp '$Script' ~/${WSL_SCRIPTNAME} && " +
               "sed -i 's/\r`$//' ~/${WSL_SCRIPTNAME} && " +
               "chmod +x ~/${WSL_SCRIPTNAME} && " +
               "~/${WSL_SCRIPTNAME} '$ScriptDir'"

    $wslArgs = @("-d", $WSL_NAME, "-u", $WSL_USER, "--cd", "~", "--", "bash", "-c", $bashCmd)

    $runParams = @{
        FilePath           = "wsl.exe"
        Arguments          = $wslArgs
        Passthrough        = $true
        TerminateOnFailure = $true
        ErrorMessage       = "Execution of $WSL_SCRIPTNAME failed in WSL container: $WSL_NAME"
    }
    $rc = RUN_COMMAND @runParams

    ECHO_OK "Success on running $WSL_SCRIPTNAME"
}

function WSL_RunBashScript
{
    param(
        [Parameter(Mandatory)][string]$BashScript,
        [Parameter(Mandatory)][string]$ErrorMessage
    )

    # Normalize to LF and encode as base64 to avoid any quoting problems
    $text = $BashScript -replace "`r`n", "`n"
    $b64  = [Convert]::ToBase64String([System.Text.UTF8Encoding]::new($false).GetBytes($text))

    $wslArgs = @("-d", $WSL_NAME, "-u", $WSL_USER, "--cd", "~", "--", "bash", "-c", "echo $b64 | base64 -d | bash")
    $rc = RUN_COMMAND -FilePath "wsl.exe" -Arguments $wslArgs -TerminateOnFailure -ErrorMessage $ErrorMessage
}

function WSL_InstallPrompt
{
    param([string]$PromptColor = '1;35')

    ECHO_PROGRESS "Installing prompt in WSL" -NoLf

    $bash = @'
rc="$HOME/.bashrc"
begin="# >>> wsl prompt >>>"
end="# <<< wsl prompt <<<"
touch "$rc"
sed -i "/$begin/,/$end/d" "$rc"
cat >> "$rc" <<'EOF'
# >>> wsl prompt >>>
WSL_PROMPT_COLOR='__PROMPT_COLOR__'
if [ -n "$WSL_DISTRO_NAME" ]; then
    PS1='\[\e[${WSL_PROMPT_COLOR}m\][$WSL_DISTRO_NAME] \u@\h\[\e[0m\]:\[\e[1;34m\]\w\[\e[0m\]\$ '
fi
# <<< wsl prompt <<<
EOF
'@
    $bash = $bash.Replace('__PROMPT_COLOR__', $PromptColor)

    WSL_RunBashScript -BashScript $bash -ErrorMessage "Installing the prompt in WSL failed: $WSL_NAME"
    ECHO_OK "Prompt installed in WSL"
}

function WSL_SeedHistory
{
    param([Parameter(Mandatory)][string]$Command)

    ECHO_PROGRESS "Seeding bash history in WSL" -NoLf

    $bash = @'
hist="$HOME/.bash_history"
cmd='__COMMAND__'
touch "$hist"
grep -qxF -- "$cmd" "$hist" || echo "$cmd" >> "$hist"
'@
    # Escape single quotes for the bash single-quoted string
    $bash = $bash.Replace('__COMMAND__', $Command.Replace("'", "'\''"))

    WSL_RunBashScript -BashScript $bash -ErrorMessage "Seeding the bash history in WSL failed: $WSL_NAME"
    ECHO_OK "Bash history seeded in WSL"
}

function WSL_CopyBuildScript
{
    <#
    Copy the build script from PROJECT_BUILDSCRIPTS (WSL view) to the WSL home,
    strip CRLF and make it executable.
    Needs ~/.wsl_build_env, so WSL_PersistEnvVars must have run before.
    If the script is not found, nothing is copied and prepare_wsl.sh does it as fallback.
    #>
    param([Parameter(Mandatory)][string]$ScriptName)

    ECHO_PROGRESS "Copying $ScriptName to WSL" -NoLf

    $bash = @'
set -e
if [ -f "$HOME/.wsl_build_env" ]; then . "$HOME/.wsl_build_env"; fi

name="__SCRIPTNAME__"
src="$PROJECT_BUILDSCRIPTS/$name"

if [ -z "$PROJECT_BUILDSCRIPTS" ] || [ ! -f "$src" ]; then
    echo "[ Warning ] $name not found in PROJECT_BUILDSCRIPTS ('$PROJECT_BUILDSCRIPTS'), prepare_wsl.sh will copy it as fallback"
    exit 0
fi

cp "$src" "$HOME/$name"
sed -i 's/\r$//' "$HOME/$name"
chmod +x "$HOME/$name"
echo "[ Info ] Copied $src -> $HOME/$name"
'@
    $bash = $bash.Replace('__SCRIPTNAME__', $ScriptName)

    WSL_RunBashScript -BashScript $bash -ErrorMessage "Copying $ScriptName to WSL failed: $WSL_NAME"
    ECHO_OK "Build script step finished ($ScriptName)"
}

function RESOLVE_WSL_PATH_VAR
{
    <#
    Resolve a folder on the Windows side and provide its WSL path.
    1. If the Windows environment variable -EnvVarWin is set, its value is used.
    2. Otherwise the folder is searched with FINDFOLDER. If it is not found,
       a warning is printed and the script continues.
    Results (global variables):
      $<EnvVarWin>   Windows path ('' if not found)
      $<WslVarName>  WSL path, as seen from WSL ('' if not found)
    #>
    param(
        [Parameter(Mandatory)][string]$EnvVarWin,     # e.g. MASTERDIR_WIN
        [Parameter(Mandatory)][string]$WslVarName,    # e.g. MASTERDIR
        [Parameter(Mandatory)][string]$NfoFile,       # e.g. ORCA_MASTER.nfo
        [Parameter(Mandatory)][string]$Description    # text shown by FINDFOLDER
    )

    $winPath = GET_ENV_VAR -Name $EnvVarWin
    if ([string]::IsNullOrWhiteSpace($winPath))
    {
        ECHO_INFO "$EnvVarWin is not set, searching for $Description"
        # Drop a stale value from an earlier call, FINDFOLDER fills the variable named by its 2nd argument
        Remove-Variable -Name $EnvVarWin -Scope Global -ErrorAction SilentlyContinue
        FINDFOLDER $NfoFile $EnvVarWin $Description
        $winPath = Get-Variable -Name $EnvVarWin -ValueOnly -ErrorAction SilentlyContinue
    }
    else
    {
        ECHO_INFO "Using $EnvVarWin=$winPath"
    }

    $wslPath = ''
    if ([string]::IsNullOrWhiteSpace($winPath))
    {
        $winPath = ''
        ECHO_WARNING "$Description not found, $WslVarName stays empty"
    }
    else
    {
        $winPath = "$winPath".Trim()
        $out = ''
        $rc = RUN_COMMAND "wsl" @("-d", $WSL_NAME, "--", "wslpath", "'$winPath'") -Output ([ref]$out) -ShowOutput:$false -TerminateOnFailure -ErrorMessage "Could not convert path with wslpath: $winPath"
        $wslPath = "$out".Trim()
        # ECHO_INFO "$WslVarName=$wslPath"
    }

    Set-Variable -Name $EnvVarWin  -Value $winPath -Scope Global
    Set-Variable -Name $WslVarName -Value $wslPath -Scope Global
    ECHO_INFO ("Setting (Windows) $EnvVarWin = $winPath" )
    ECHO_INFO ("Setting (WSL)     $WslVarName = $wslPath" )
}

function WSL_PersistEnvVars
{
    param(
        [Parameter(Mandatory)][hashtable]$Variables,
        [string[]]$PathVariables = @(),            # Windows paths, converted with wslpath on every load
        [string]$EnvFileName = '.wsl_build_env'
    )

    ECHO_PROGRESS "Persisting environment variables in WSL" -NoLf

    $lines = New-Object System.Collections.Generic.List[string]
    foreach ($name in $Variables.Keys)
    {
        if ($name -notmatch '^[A-Za-z_][A-Za-z0-9_]*$') { throw "Invalid variable name: '$name'" }

        # Escape single quotes for a bash single-quoted string
        $value = ([string]$Variables[$name]).Replace("'", "'\''")

        if ($PathVariables -contains $name) { $lines.Add("export ${name}=`"`$(wslpath -a -u '$value')`"") }
        else                                { $lines.Add("export ${name}='$value'") }
    }

    $bash = @'
envfile="$HOME/__ENVFILE__"
cat > "$envfile" <<'WSL_ENV_EOF'
__ENVBODY__
WSL_ENV_EOF

begin="# >>> wsl build env >>>"
end="# <<< wsl build env <<<"
for rc in "$HOME/.bashrc" "$HOME/.profile"; do
    touch "$rc"
    sed -i "/$begin/,/$end/d" "$rc"
    printf '%s\n[ -f "$HOME/%s" ] && . "$HOME/%s"\n%s\n' "$begin" "__ENVFILE__" "__ENVFILE__" "$end" >> "$rc"
done
'@
    $bash = $bash.Replace('__ENVFILE__', $EnvFileName).Replace('__ENVBODY__', ($lines -join "`n"))

    WSL_RunBashScript -BashScript $bash -ErrorMessage "Persisting environment variables in WSL failed: $WSL_NAME"
    ECHO_OK "Environment variables persisted in WSL ($EnvFileName)"
}

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
Write-Host ""
Write-Host "[ Info ] Compilation to build on Windows -> WSL an Orca App for ${BUILD_TARGET} (${BASEDISTRO})"
Write-Host ""
Write-Host "[ Info ] Looking for required shared powerscript functions"
$SharedFuncs = FIND_SHARED_FUNCS 
#    Write-Host "[ Error ] sharedfuncs.ps1 not found. Set SHARED_BUILDSCRIPTS_WINDOWS to its full path and try again." -ForegroundColor Red


# Dot-source at script level (not inside a function), so the functions stay available below
Write-Host "[ Info ] Loading shared functions: ${SharedFuncs}"
. $SharedFuncs
WSL_UnregisterOldContainer
WSL_CreateNewContailer
WSL_CreateUser
WSL_Terminate
WSL_InstallPrompt -PromptColor '1;35'
WSL_SeedHistory -Command "$WSL_HISTORY"
WSL_CreatePathes
# Add more entries separated by semicolon ";"
WSL_PersistEnvVars @{ MASTERDIR = $MASTERDIR; PROJECT_BUILDSCRIPTS=$PROJECT_BUILDSCRIPTS;SHARED_BUILDSCRIPTS_LINUX=$SHARED_BUILDSCRIPTS_LINUX; WSL_BUILDSCRIPT=$WSL_BUILDSCRIPT }
WSL_CopyBuildScript -ScriptName $WSL_BUILDSCRIPT
WSL_RunWithScript
