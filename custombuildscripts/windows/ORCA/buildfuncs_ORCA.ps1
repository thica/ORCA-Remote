$global:BFC_FILE = $PSCommandPath
ECHO_INFO "$($global:grey_italic)Loading $(Split-Path $global:BFC_FILE -Leaf), Version: $((Get-Item $global:BFC_FILE).LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss'))$($global:end)"


function PREPARE_SOURCES {
    Set-Location -Path $HOME

    ECHO_INFO "Preparing sources ...."
    # Source Folder
    $global:VAR_SOURCE = Join-Path -Path $global:SOURCEDIR -ChildPath "src"

    # ECHO "Copy from $MASTERDIR\src to $VAR_SOURCE"
    COPY_SOURCES $global:SOURCEDIR
    # ECHO "Removing work-copy of sources in $TARGETDIR"
    REMOVE_FOLDER $global:TARGETDIR "SILENT"
    CREATE_FOLDER $global:TARGETDIR "SILENT"

    ECHO_INFO "Create work-copy of sources in $global:TARGETDIR from $global:VAR_SOURCE" -NoLf

    try {
        Copy-Item -Path "$global:VAR_SOURCE\*.py" -Destination "$global:TARGETDIR\" -Force -ErrorAction Stop
    }
    catch {
        ECHO_INFO "Copy sources failed (*.py)"
        exit 1
    }

    try {
        Copy-Item -Path "$global:VAR_SOURCE\*.txt" -Destination "$global:TARGETDIR\" -Force -ErrorAction Stop
    }
    catch {
        ECHO_INFO "Copy sources failed (*.txt)"
        exit 1
    }

    try {
        Copy-Item -Path "$global:VAR_SOURCE\languages" -Destination "$global:TARGETDIR\" -Recurse -Force -ErrorAction Stop
    }
    catch {
        ECHO_INFO "Copy sources languages failed"
        exit 1
    }

    try {
        Copy-Item -Path "$global:VAR_SOURCE\ORCA" -Destination "$global:TARGETDIR\" -Recurse -Force -ErrorAction Stop
    }
    catch {
        ECHO_INFO "Copy sources subs failed"
        exit 1
    }

    # Alle .ini-Dateien im Zielordner rekursiv löschen
    Get-ChildItem -Path $global:TARGETDIR -Filter "*.ini" -File -Recurse | Remove-Item -Force

    # Actions-Unterordner anlegen und XML kopieren
    $global:TargetActions = Join-Path -Path $global:TARGETDIR -ChildPath "actions"
    New-Item -Path $global:TargetActions -ItemType Directory -Force | Out-Null

    try {
        Copy-Item -Path "$global:VAR_SOURCE\actions\actionsfallback.xml" -Destination $global:TargetActions -Force -ErrorAction Stop
    }
    catch {
        ECHO_INFO "Copy actions subs failed"
        exit 1
    }

    ECHO_OK "Created work-copy of sources in $global:TARGETDIR from $global:VAR_SOURCE"

    # --- Version aus App.py auslesen ---
    ECHO_INFO "Looking for Version in $global:TARGETDIR\ORCA\App.py" -NoLf
    $fil = Join-Path -Path $global:TARGETDIR -ChildPath "ORCA\App.py"
    $global:varORCAVERSIONFILE = ""

    if (Test-Path -Path $fil -PathType Leaf) {
        $match = Select-String -Path $fil -Pattern "self\.sVersion=" | Select-Object -First 1
        if ($match) {
            # Alles nach '=' und vor ':', danach Leerzeichen, Zeilenumbrüche und Anführungszeichen entfernen
            $rawVal = ($match.Line -split '=', 2)[1]
            $global:varORCAVERSIONFILE = ($rawVal -split ':', 2)[0].Trim().Trim('"')
        }
    }

    $global:varORCAVERSION = $varORCAVERSIONFILE
    $env:varORCAVERSION = $varORCAVERSIONFILE

    if (-not [string]::IsNullOrEmpty($global:varORCAVERSION)) {
        ECHO_OK "${global:SOURCES}: Version found in $global:TARGETDIR\ORCA\App.py: [$($global:varORCAVERSION)]"
    }
    else {
        ECHO_ERROR "No Version found in $global:TARGETDIR\ORCA\App.py"
        exit 1
    }

    # --- Branch aus App.py auslesen ---
    ECHO_INFO "Looking for Branch in $global:TARGETDIR\ORCA\App.py" -NoLf
    $global:varORCABRANCH_RAW = ""

    if (Test-Path -Path $fil -PathType Leaf) {
        $match = Select-String -Path $fil -Pattern "self\.sBranch=" | Select-Object -First 1
        if ($match) {
            $rawVal = ($match.Line -split '=', 2)[1]
            $global:varORCABRANCH_RAW = ($rawVal -split ':', 2)[0].Trim().Trim('"')
        }
    }

    $global:varORCABRANCH = $global:varORCABRANCH_RAW
    $env:varORCABRANCH = $global:varORCABRANCH_RAW

    if (-not [string]::IsNullOrEmpty($global:varORCABRANCH)) {
        ECHO_OK "${global:SOURCES}: Branch found in $global:TARGETDIR\ORCA\App.py: [$($global:varORCABRANCH)]"
    }
    else {
        ECHO_ERROR "No Branch found in $global:TARGETDIR\ORCA\App.py:"
        exit 1
    }

    # Target Path on Android (must contain 2 dots ?)
    $global:varDOMAIN = "org.orca.orcaremote"
    # Title
    $global:varAPPNAME1 = "ORCA Open Remote Control Application"
    # Automatic Created Filename, blanks excluded
    $global:varAPPNAME2 = "ORCAOpenRemoteControlApplication"
    # varname for final package (export)
    $global:varAPPNAME4 = "ORCARemoteControl"
    $env:varAPPNAME4 = "ORCARemoteControl"
    # filename prefix for final zip
    $global:varAPPNAME3 = "orca"
}

function COPY_SOURCES {
    param(
        [Parameter(Mandatory)]
        [string]$COPY_SOURCES_TARGETDIR
    )

    ECHO_INFO "Create local copy of Master ($MASTERDIR to $COPY_SOURCES_TARGETDIR)" -NoLf
    REMOVE_FOLDER $COPY_SOURCES_TARGETDIR "SILENT"

    # Zielordner anlegen, falls durch REMOVE_FOLDER gelöscht
    if (-not (Test-Path -Path $COPY_SOURCES_TARGETDIR)) {
        New-Item -Path $COPY_SOURCES_TARGETDIR -ItemType Directory -Force | Out-Null
    }

    # Robocopy-Argumente definieren (/E = rekursiv inkl. leerer Ordner, /XD = Ordner ausschließen, /XF = Dateien ausschließen)
    $robocopyArgs = @(
        $MASTERDIR,
        $COPY_SOURCES_TARGETDIR,
        "/E",
        "/NP", # Kein Fortschrittsbalken in Prozent (hält das Logfile sauber)
        "/XD", ".git", "__pycache*", "tvlogos*", "docs", "PyCharm Project*",
        "/XF", "__pycache*", "tvlogos*", "PyCharm Project*"
    )

    # Ausführen und Ausgabe an das Logfile anhängen
    & robocopy @robocopyArgs | Out-File -FilePath $LOGFILE -Append -Encoding UTF8
    # WICHTIG: Robocopy gibt bei Erfolg Exit-Codes von 0 bis 7 zurück (ab 8 ist es ein echter Fehler)
    if ($LASTEXITCODE -lt 8) {
        ECHO_OK "Created local copy of Master ($MASTERDIR to $COPY_SOURCES_TARGETDIR)"
    }
    else {
        ECHO_ERROR "Create local copy of Master ($MASTERDIR to $COPY_SOURCES_TARGETDIR)"
        exit 1
    }
}


function PYINSTALLER_ADD_PROJECTPACKAGES()
{
    #further  modules reqired by ORCA
    ECHO_INFO "Installing further dependencies for ORCA"
    PIP_INSTALL  "future"
    PIP_INSTALL  "plyer"
    PIP_INSTALL  "rsa"
    PIP_INSTALL  "pyasn1"
    PIP_INSTALL  "wakeonlan"
    PIP_INSTALL  "ws4py"
    PIP_INSTALL  "httplib2"
    PIP_INSTALL  "pycparser"
    PIP_INSTALL  "mwclient"
    PIP_INSTALL  "netifaces"
    PIP_INSTALL  "pillow"
    PIP_INSTALL  "adb-shell"
    PIP_INSTALL  "certifi"
    PIP_INSTALL  "telnetlib3"
    PIP_INSTALL  "demjson3"
    PIP_INSTALL  "requests_oauthlib"
    PIP_INSTALL  "oauthlib"
    PIP_INSTALL  "websockets"
    PIP_INSTALL  "charset-normalizer"
    PIP_INSTALL  "ifaddr"
    PIP_INSTALL  "ffpyplayer"

    # PIP_INSTALL  "libbz2"
    # PIP_INSTALL  "liblzma"
    # PIP_INSTALL  "urllib3"
    # ,libbz2,liblzma,urllib3,idna,charset-normalizer,certifi
}

function WINDOWS_FIND_ISCC
{
    # 1. Explicit override, e.g. $env:ISCC_EXE = 'D:\Tools\Inno Setup 6\ISCC.exe'
    if ($env:ISCC_EXE -and (Test-Path -LiteralPath $env:ISCC_EXE)) { return $env:ISCC_EXE }

    # 2. PATH
    $Cmd = Get-Command 'ISCC.exe' -ErrorAction SilentlyContinue
    if ($Cmd) { return $Cmd.Source }

    # 3. Uninstall registry entries written by the Inno Setup installer
    $RegPaths = @(
        'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
        'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*'
    )
    foreach ($Entry in (Get-ItemProperty -Path $RegPaths -ErrorAction SilentlyContinue))
    {
        if ($Entry.DisplayName -like 'Inno Setup*' -and $Entry.InstallLocation)
        {
            $Iscc = Join-Path $Entry.InstallLocation 'ISCC.exe'
            if (Test-Path -LiteralPath $Iscc) { return $Iscc }
        }
    }

    # 4. Any 'Inno Setup*' folder in the usual program directories (newest version first)
    $Roots = @(${env:ProgramFiles(x86)}, ${env:ProgramFiles}, "${env:LOCALAPPDATA}\Programs")
    foreach ($Root in $Roots)
    {
        if (-not $Root) { continue }
        $Folders = Get-ChildItem -Path $Root -Filter 'Inno Setup*' -Directory -ErrorAction SilentlyContinue |
                   Sort-Object Name -Descending
        foreach ($Folder in $Folders)
        {
            $Iscc = Join-Path $Folder.FullName 'ISCC.exe'
            if (Test-Path -LiteralPath $Iscc) { return $Iscc }
        }
    }
    return $null
}
function PREPARE_BINARIES
{
    # Derive the PyInstaller output folder directly from BUILD_BIN
    $DistDir     = Split-Path -Parent $BUILD_BIN
    $BinName     = Split-Path -Leaf   $BUILD_BIN
    $IconSource  = Join-Path $MASTERDIR 'custombuildscripts\windows\ORCA\ORCA.ico'
    $IssFile     = Join-Path $BUILDDIR  'ORCA.iss'

    # Make branch and version safe for use in a file name
    $SafeBranch  = $varORCABRANCH  -replace '[^\w\.\-]', '_'
    $SafeVersion = $varORCAVERSION -replace '[^\w\.\-]', '_'
    $OutputBase  = "${varAPPNAME4}_${SafeBranch}_${SafeVersion}_windows_x64"
    $OutputSetup = Join-Path $BUILDDIR "${OutputBase}.exe"
    # Folder name below %APPDATA% (must match the name returned by ORCA_App.name)
    $UserDataDirName = 'ORCA'

    ECHO_INFO "Preparing Inno Setup installer for Windows ..."

    if (-not $UserDataDirName -or $UserDataDirName -match '[\\/:*?"<>|]')
    {
        ECHO_ERROR "UserDataDirName is empty or contains invalid characters: '${UserDataDirName}'"
        exit 1
    }


    $IsccExe = WINDOWS_FIND_ISCC
    if (-not $IsccExe)
    {
        ECHO_ERROR "Inno Setup compiler (ISCC.exe) not found. Install it with: winget install --id JRSoftware.InnoSetup"
        exit 1
    }

    if (-not (Test-Path -LiteralPath $BUILD_BIN))
    {
        ECHO_ERROR "PyInstaller output not found: ${BUILD_BIN}"
        exit 1
    }

    # Make sure the output folder exists
    if (-not (Test-Path -LiteralPath $BUILDDIR -PathType Container))
    {
        CREATE_FOLDER $BUILDDIR
    }

    # Clean previous build artifacts
    if (Test-Path -LiteralPath $IssFile)     { $null = DELETE_FILE $IssFile }
    if (Test-Path -LiteralPath $OutputSetup) { $null = DELETE_FILE $OutputSetup }

    # Optional lines, only written if the data is available
    $IconLine = ''
    if (Test-Path -LiteralPath $IconSource) { $IconLine = "SetupIconFile=${IconSource}" }

    # VersionInfoVersion must be numeric (a.b[.c[.d]])
    $VersionInfoLine = ''
    if ($varORCAVERSION -match '^\d+(\.\d+){1,3}$') { $VersionInfoLine = "VersionInfoVersion=${varORCAVERSION}" }

    ECHO_INFO "Create Inno Setup script: ${IssFile}"
    $IssContent = @"
; Generated by PREPARE_BINARIES - do not edit, changes are overwritten on the next build
[Setup]
; AppId must stay the same for all versions, otherwise upgrades are not recognized
AppId={{8F3C2B1A-6D4E-4A57-9B0C-2E7A1D5F4C93}
AppName=ORCA
AppVersion=${varORCAVERSION}
AppPublisher=Carsten Thielepape
AppPublisherURL=https://www.orca-remote.org
DefaultDirName={autopf}\ORCA
DefaultGroupName=ORCA
UninstallDisplayIcon={app}\${BinName}
OutputDir=${BUILDDIR}
OutputBaseFilename=${OutputBase}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=admin
;PrivilegesRequiredOverridesAllowed=dialog
${IconLine}
${VersionInfoLine}

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "${DistDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\ORCA"; Filename: "{app}\${BinName}"
Name: "{group}\{cm:UninstallProgram,ORCA}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\ORCA"; Filename: "{app}\${BinName}"; Tasks: desktopicon

[Run]
Filename: "{app}\${BinName}"; Description: "{cm:LaunchProgram,ORCA}"; Flags: nowait postinstall skipifsilent

[CustomMessages]
english.RemoveUserData=Do you also want to delete the ORCA user data (settings, logs, downloaded files)?%n%n%1%n%nThis cannot be undone.
german.RemoveUserData=Sollen auch die ORCA-Benutzerdaten (Einstellungen, Logs, heruntergeladene Dateien) gelöscht werden?%n%n%1%n%nDies kann nicht rückgängig gemacht werden.

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  UserDataDir: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    UserDataDir := ExpandConstant('{userappdata}\${UserDataDirName}');
    if DirExists(UserDataDir) then
    begin
      // Default answer is NO, also used for silent uninstalls: data is kept
      if SuppressibleMsgBox(FmtMessage(CustomMessage('RemoveUserData'), [UserDataDir]), mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES then
        DelTree(UserDataDir, True, True, True);
    end;
  end;
end;

"@

    # Write as UTF-8 with BOM so Inno Setup reads non-ASCII characters correctly
    [System.IO.File]::WriteAllText($IssFile, $IssContent, (New-Object System.Text.UTF8Encoding($true)))

    ECHO_INFO "Build the installer with Inno Setup ..." -NoLf
    $IsccLog    = Join-Path $BUILDDIR 'iscc.log'
    $IsccErrLog = Join-Path $BUILDDIR 'iscc_stderr.log'

    # Redirect all compiler output into log files instead of the screen
    $IsccProc = Start-Process -FilePath $IsccExe -ArgumentList "`"${IssFile}`"" -Wait -PassThru -NoNewWindow -RedirectStandardOutput $IsccLog -RedirectStandardError $IsccErrLog

    if ($IsccProc.ExitCode -ne 0)
    {
        ECHO_ERROR "Inno Setup compiler failed with exit code $($IsccProc.ExitCode), see ${IsccLog}. Last lines:"
        Get-Content -LiteralPath $IsccLog    -Tail 20 | ForEach-Object { ECHO_ERROR $_ }
        Get-Content -LiteralPath $IsccErrLog -Tail 20 | ForEach-Object { ECHO_ERROR $_ }
        exit 1
    }
    ECHO_INFO "Built the installer with Inno Setup, output written to: ${IsccLog}"

    if (-not (Test-Path -LiteralPath $OutputSetup))
    {
        ECHO_ERROR "Installer was not created: ${OutputSetup}"
        exit 1
    }

    if (-not $UPLOADDIR)
    {
        ECHO_ERROR "No upload directory configured, UPLOADDIR is not se"
        exit 1
    }
    elseif (-not (Test-Path -LiteralPath $UPLOADDIR -PathType Container))
    {
        ECHO_ERROR "Upload directory does not exist, windows installation file not copied: ${UPLOADDIR}"
        exit 1
    }
    else
    {
        $null = COPY_FILE $OutputSetup (Join-Path $UPLOADDIR "${OutputBase}.exe") "Copy windows installation file"
    }
}