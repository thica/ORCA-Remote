#Requires -Version 5.1
# ============================================================================
# publish_github_release.ps1 - uploads the ORCA binaries of the current version to GitHub
#
# - Reads version and branch from src\ORCA\App.py (self.sVersion / self.sBranch)
# - Collects ORCARemoteControl_<branch>_<version>_* from the uploads folder (ORCA_UPLOADS.nfo)
# - Creates (or reuses) the GitHub release "Binaries_" + ORCAGITHUBSERVERPATH, $var(REPVERSION) is replaced by the
#   integer version (e.g. ORCA_$var(REPVERSION) -> Binaries_ORCA_7000000). The repository release uses the same
#   path with the prefix "Repository_" (see cGithub), so both names come from one variable
# - The release is published immediately and marked as "Latest"
# - The description contains the section of the version from ReleaseNotes.md ("## 7.0.0 ..."), without it the script aborts
# - Uploads all binaries plus SHA256SUMS.txt, existing assets with the same name are replaced
#
# Required environment variables (the same as used by the ORCA development environment):
#   ORCAGITHUBSERVER             repository as owner/repository, e.g. thica/ORCA-Remote
#   ORCAGITHUBSERVERPATH         release path without prefix, e.g. ORCA_$var(REPVERSION)
#   ORCAGITHUBTOKEN              fine grained token with Contents: Read and write (user environment variable)
#
# Note: a new tag points to the latest commit of the default branch, so commit and push first.
# Runs in Windows PowerShell 5.1 and in PowerShell 7.
# ============================================================================

$global:SOURCES    = "ORCA"
$global:PROJECT    = $SOURCES + "_PUBLISH"
$global:LOGFILE    = "$HOME/logfile_${PROJECT}.txt"
$global:INITSHARED = 0

$GITHUB_API        = "https://api.github.com"
$GITHUB_UPLOAD     = "https://uploads.github.com"
$RELEASE_PREFIX    = "Binaries_"
$REPOSITORY_PREFIX = "Repository_"

. "$PSScriptRoot\..\shared_windows_funcs\sharedfuncs.ps1"

# ---------- Helpers ----------

function GET_APP_VALUE {
    # Reads a value like: self.sVersion="7.0.0" from App.py
    param([string]$FileName, [string]$Name)
    $match = Select-String -LiteralPath $FileName -Pattern "self\.$Name=" | Select-Object -First 1
    if (-not $match) { return '' }
    $rawVal = ($match.Line -split '=', 2)[1]
    return $rawVal.Trim().Trim('"').Trim("'")
}

function TO_INT_VERSION {
    # Same rule as ToIntVersion in ORCA: 7.0.0 -> 7000000
    param([string]$Version)
    $parts = $Version.Split('.')
    if ($parts.Count -ne 3) { ECHO_FATAL "Invalid version string: [$Version]" }
    return ([int]$parts[0]) * 1000000 + ([int]$parts[1]) * 1000 + [int]$parts[2]
}

function GET_RELEASE_NOTES {
    # Returns the section "## <version> ..." of the release notes up to the next version, empty if missing or without text
    param([string]$FileName, [string]$Version)
    $text  = [System.IO.File]::ReadAllText($FileName, [System.Text.Encoding]::UTF8).Replace("`r`n", "`n")
    $match = [regex]::Match($text, "(?ms)^## $([regex]::Escape($Version))(?![\w.])[^\n]*\n(?<notes>.*?)(?=^## |\z)")
    if (-not $match.Success -or -not $match.Groups['notes'].Value.Trim()) { return '' }
    return $match.Value.Trim()
}

function GITHUB_HEADERS {
    return @{
        'Authorization'        = "Bearer $($env:ORCAGITHUBTOKEN)"
        'Accept'               = 'application/vnd.github+json'
        'X-GitHub-Api-Version' = '2022-11-28'
        'User-Agent'           = 'ORCA-Publish'
    }
}

function GITHUB_GET_STATUS {
    # Returns the HTTP status code of an exception from Invoke-RestMethod (0 if unknown)
    param($ErrorRecord)
    try { return [int]$ErrorRecord.Exception.Response.StatusCode } catch { return 0 }
}

function GITHUB_GET_RELEASE {
    # Returns the release object of a tag or $null, if it does not exist
    param([string]$Tag)
    try {
        return Invoke-RestMethod -Method Get -Uri "$GITHUB_API/repos/$GITHUB_REPOSITORY/releases/tags/$Tag" -Headers (GITHUB_HEADERS)
    }
    catch {
        if ((GITHUB_GET_STATUS $_) -eq 404) { return $null }
        ECHO_FATAL "GitHub: can't read release $Tag ($($_.Exception.Message))"
    }
}

function GITHUB_CREATE_RELEASE {
    param([string]$Tag, [string]$Name, [string]$Body)
    $data = @{
        tag_name    = $Tag
        name        = $Name
        body        = $Body
        draft       = $false
        prerelease  = $false
        make_latest = 'true'
    } | ConvertTo-Json
    try {
        return Invoke-RestMethod -Method Post -Uri "$GITHUB_API/repos/$GITHUB_REPOSITORY/releases" -Headers (GITHUB_HEADERS) -Body ([System.Text.Encoding]::UTF8.GetBytes($data)) -ContentType 'application/json; charset=utf-8'
    }
    catch {
        ECHO_FATAL "GitHub: can't create release $Tag ($($_.Exception.Message))"
    }
}

function GITHUB_UPDATE_RELEASE {
    # Updates name / body of an existing release and marks it as latest
    param($Release, [string]$Name, [string]$Body)
    $data = @{
        name        = $Name
        body        = $Body
        draft       = $false
        prerelease  = $false
        make_latest = 'true'
    } | ConvertTo-Json
    try {
        return Invoke-RestMethod -Method Patch -Uri "$GITHUB_API/repos/$GITHUB_REPOSITORY/releases/$($Release.id)" -Headers (GITHUB_HEADERS) -Body ([System.Text.Encoding]::UTF8.GetBytes($data)) -ContentType 'application/json; charset=utf-8'
    }
    catch {
        ECHO_FATAL "GitHub: can't update release $($Release.tag_name) ($($_.Exception.Message))"
    }
}

function GITHUB_LIST_ASSETS {
    param($Release)
    $assets = @()
    $page = 1
    while ($true) {
        try {
            $result = @(Invoke-RestMethod -Method Get -Uri "$GITHUB_API/repos/$GITHUB_REPOSITORY/releases/$($Release.id)/assets?per_page=100&page=$page" -Headers (GITHUB_HEADERS))
        }
        catch {
            ECHO_FATAL "GitHub: can't list assets ($($_.Exception.Message))"
        }
        $assets += $result
        if ($result.Count -lt 100) { break }
        $page++
    }
    return $assets
}

function GITHUB_UPLOAD_ASSET {
    # Uploads a file, an existing asset with the same name is deleted first
    param($Release, [System.IO.FileInfo]$File, $Assets)

    $old = $Assets | Where-Object { $_.name -eq $File.Name } | Select-Object -First 1
    if ($old) {
        ECHO_INFO "Replacing existing asset $($File.Name)"
        try {
            Invoke-RestMethod -Method Delete -Uri "$GITHUB_API/repos/$GITHUB_REPOSITORY/releases/assets/$($old.id)" -Headers (GITHUB_HEADERS) | Out-Null
        }
        catch {
            ECHO_FATAL "GitHub: can't delete asset $($File.Name) ($($_.Exception.Message))"
        }
    }

    $sizeMB = [math]::Round($File.Length / 1MB, 1)
    ECHO_PROGRESS "Uploading $($File.Name) ($sizeMB MB) ....." -NoLf
    $name = [System.Uri]::EscapeDataString($File.Name)
    try {
        Invoke-RestMethod -Method Post -Uri "$GITHUB_UPLOAD/repos/$GITHUB_REPOSITORY/releases/$($Release.id)/assets?name=$name" -Headers (GITHUB_HEADERS) -InFile $File.FullName -ContentType 'application/octet-stream' -TimeoutSec 1800 | Out-Null
    }
    catch {
        ECHO_FATAL "GitHub: can't upload $($File.Name) ($($_.Exception.Message))"
    }
    ECHO_OK "Uploaded $($File.Name) ($sizeMB MB)"
}

# ---------- Main ----------

# Windows PowerShell 5.1 might not use TLS 1.2 by default
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

INIT_LOGFILE "Publish $SOURCES binaries to GitHub"
STARTTIMER

foreach ($name in 'ORCAGITHUBSERVER', 'ORCAGITHUBSERVERPATH', 'ORCAGITHUBTOKEN') {
    if (-not [System.Environment]::GetEnvironmentVariable($name)) { ECHO_FATAL "$name is not set (environment variable), aborting" }
}
$GITHUB_REPOSITORY = $env:ORCAGITHUBSERVER.Trim().Trim('/')
if ($GITHUB_REPOSITORY.Split('/').Count -ne 2) { ECHO_FATAL "ORCAGITHUBSERVER must be given as owner/repository: [$GITHUB_REPOSITORY]" }

$appFile = [System.IO.Path]::GetFullPath("$PSScriptRoot\..\..\src\ORCA\App.py")
if (-not (Test-Path -LiteralPath $appFile -PathType Leaf)) { ECHO_FATAL "App.py not found: $appFile" }
$version = GET_APP_VALUE -FileName $appFile -Name 'sVersion'
$branch  = GET_APP_VALUE -FileName $appFile -Name 'sBranch'
if (-not $version -or -not $branch) { ECHO_FATAL "Version or branch not found in $appFile" }
$intVersion = TO_INT_VERSION $version
$tag        = $RELEASE_PREFIX + $env:ORCAGITHUBSERVERPATH.Trim().Trim('/').Replace('$var(REPVERSION)', [string]$intVersion)
$title      = "Binaries ORCA $version ($branch)"
ECHO_OK "ORCA version $version ($branch), repository $GITHUB_REPOSITORY, release tag $tag"

$notesFile = [System.IO.Path]::GetFullPath("$PSScriptRoot\..\..\ReleaseNotes.md")
if (-not (Test-Path -LiteralPath $notesFile -PathType Leaf)) { ECHO_FATAL "ReleaseNotes.md not found: $notesFile" }
$notes = GET_RELEASE_NOTES -FileName $notesFile -Version $version
if (-not $notes) { ECHO_FATAL "No release notes for version $version found in $notesFile, add a section '## $version ($branch)' first" }
ECHO_OK "Found release notes for version $version"

FINDFOLDER "${SOURCES}_UPLOADS.nfo" UPLOADDIR  "$SOURCES Uploads"

$files = @(Get-ChildItem -LiteralPath $UPLOADDIR -File -Filter "ORCARemoteControl_${branch}_${version}_*" | Sort-Object Name)
if ($files.Count -eq 0) { ECHO_FATAL "No binaries ORCARemoteControl_${branch}_${version}_* found in $UPLOADDIR" }
foreach ($file in $files) { ECHO_INFO "Found $($file.Name) ($([math]::Round($file.Length / 1MB, 1)) MB, $($file.LastWriteTime))" }

# Checksums for all binaries
$sumsFile = Join-Path ([System.IO.Path]::GetTempPath()) 'SHA256SUMS.txt'
$lines = foreach ($file in $files) { "$((Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLower())  $($file.Name)" }
[System.IO.File]::WriteAllText($sumsFile, (($lines -join "`n") + "`n"), (New-Object System.Text.UTF8Encoding($false)))
ECHO_OK "Created SHA256SUMS.txt"

$assetList = ($files | ForEach-Object { "- ``$($_.Name)``" }) -join "`n"
$body = @"
$notes

## Binaries

$assetList

The checksums are in ``SHA256SUMS.txt``.
Definitions, interfaces, scripts and other resources are loaded by ORCA from the repository release ``Repository_ORCA_$intVersion``.
"@
$body = $body.Replace("`r`n", "`n")

# The app loads its resources from the repository release of the same version, so it must be online first
$repTag     = $tag -replace "^$RELEASE_PREFIX", $REPOSITORY_PREFIX
$repRelease = GITHUB_GET_RELEASE $repTag
if (-not $repRelease) { ECHO_FATAL "Repository release $repTag not found, publish the repository first" }
if (@($repRelease.assets).Count -eq 0) { ECHO_FATAL "Repository release $repTag has no files, publish the repository first" }
ECHO_OK "Repository release $repTag is online"

$release = GITHUB_GET_RELEASE $tag
if ($release) {
    ECHO_INFO "Release $tag exists, updating it"
    $release = GITHUB_UPDATE_RELEASE -Release $release -Name $title -Body $body
}
else {
    ECHO_INFO "Creating release $tag"
    $release = GITHUB_CREATE_RELEASE -Tag $tag -Name $title -Body $body
}
ECHO_OK "Release $tag ready"

$assets = GITHUB_LIST_ASSETS $release
foreach ($file in $files) {
    GITHUB_UPLOAD_ASSET -Release $release -File $file -Assets $assets
}
GITHUB_UPLOAD_ASSET -Release $release -File (Get-Item -LiteralPath $sumsFile) -Assets $assets
Remove-Item -LiteralPath $sumsFile -Force -ErrorAction SilentlyContinue

ECHO_OK "Published: $($release.html_url)"
ENDTIMER
ECHO_INFO "Done/Finished"
