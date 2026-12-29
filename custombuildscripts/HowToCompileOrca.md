# How to compile ORCA

This guide describes how to build the ORCA packages for Android, Linux and Windows. You do not need to build a package to run ORCA from the sources, see the page "Development Environment" in the [wiki](https://github.com/thica/ORCA-Remote/wiki).

## Supported hosts and targets

The builds for Android and Linux run in an isolated Ubuntu system, so they do not change your own system. On Windows this is WSL2, on Linux this is Distrobox.

| Host | Target | Build runs in | Result |
| :--- | :--- | :--- | :--- |
| Windows | Android | WSL2 | `.apk` |
| Windows | Linux | WSL2 | `.AppImage` |
| Windows | Windows | directly on the host | `.exe` (installer) |
| Linux | Android | Distrobox | `.apk` |
| Linux | Linux | Distrobox | `.AppImage` |

macOS and iOS are not supported, as no Apple hardware is available to build and test.

## Prerequisites

**Windows host**

* For Android and Linux packages: WSL2
* For Windows packages: Python (`python` must be on the PATH) and Inno Setup (`winget install --id JRSoftware.InnoSetup`)
* If Windows blocks the downloaded PowerShell scripts, run this once in the folder `custombuildscripts`:

  ```powershell
  Get-ChildItem '.' -Recurse -Include *.ps1,*.psm1,*.psd1 | Unblock-File
  ```

**Linux host**

* Distrobox and Podman: `sudo apt install distrobox podman`

**All hosts**

Get the ORCA sources from GitHub, they include the build scripts. Then create three folders with an empty marker file each. The build stops, if one of them can not be found:

| Marker file | Purpose of the folder |
| :--- | :--- |
| `ORCA_UPLOADS.nfo` | The build scripts copy the finished packages into this folder |
| `ORCA_SECRETS.nfo` | Keys and passwords, see [Secrets and signing](#secrets-and-signing). Can be empty except for the marker file |
| `ORCA_SNAPSHOTS.nfo` | Frozen versions of external tools. Currently not in use, but the folder is required |

Keep the secrets folder outside of the ORCA sources, so that it is never published by accident. See [How the folders are found](#how-the-folders-are-found) for possible locations.

## Quick start

All paths are relative to `custombuildscripts`.

### Android and Linux packages on Windows

| | Android | Linux |
| :--- | :--- | :--- |
| Folder | `android/ORCA/compile_orca_4_android_using_wsl` | `debian/ORCA/compile_orca_4_debian_using_wsl` |
| First build | `wsl_compile_orca_android_reinit.ps1` | `wsl_compile_orca_debian_reinit.ps1` |
| Further builds | `wsl_recompile_orca_android.ps1` | `wsl_recompile_orca_debian.ps1` |
| Only open a shell | `wsl_start_orca_android.ps1` | `wsl_start_orca_debian.ps1` |
| WSL distribution | `Ubuntu-26.04_Android_Build` | `Ubuntu-26.04_Debian_Build` |

* **reinit** creates the WSL distribution from scratch and starts the first build. **An existing distribution with this name is deleted without a question, including all files in it.**
* **recompile** reuses the existing distribution and is much faster. It opens a shell after the build. With the parameter `-NoShell` it returns the exit code instead, e.g. for an external tool in PyCharm.

The scripts in the repository are used directly, with one exception: `compile_ORCA_4android.sh` and `compile_ORCA_4debian.sh` are copied into the WSL distribution. If you change one of them, run the reinit script again.

### Android and Linux packages on Linux

| | Android | Linux |
| :--- | :--- | :--- |
| Folder | `android/ORCA/compile_orca_4_android_using_distrobox` | `debian/ORCA/compile_orca_4_debian_using_distrobox` |
| First build | `dtb_compile_orca_android_reinit.sh` | `dtb_compile_orca_linux_reinit.sh` |
| Open the container | `dtb_start_for_orca_android.sh` | `dtb_start_for_orca_linux.sh` |
| Further builds (in the container) | `./compile_ORCA_4android.sh` | `./compile_ORCA_4debian.sh` |

The reinit script deletes and creates the container and its home folder (`~/distrobox-homes/<container name>`).

### Windows package

Run `windows/ORCA/init_pyinstaller.ps1`. The first run creates a Python environment and installs all packages, further runs reuse it.

All build files are located in the folder given by the environment variable `ORCABUILDHOME`. The default is `%TEMP%\ORCA_BUILD`. To start from scratch, delete this folder.

### Result and log files

The finished packages are copied into the folder with the marker file `ORCA_UPLOADS.nfo`. The names contain the branch and the version from `src/ORCA/App.py`, e.g. `ORCARemoteControl_Geneva_7.0.0_android.apk`.

The log files are in the home folder of the system, in which the build runs (WSL distribution, container or Windows):

* `logfile_ORCA_ANDROID.txt`
* `logfile_ORCA_DEBIAN.txt`
* `logfile_ORCA_WINDOWS.txt`

## How the folders are found

The build scripts do not use fixed paths. Each required folder contains a marker file (`.nfo`), which is searched in this order:

| | Linux, WSL and Distrobox | Windows |
| :--- | :--- | :--- |
| 1 | `/mnt/c/Development/Orca/Development` | `<drive>:\Development\Orca\Development` on all fixed drives |
| 2 | `/media/c/Development/Orca/Development` | Your home folder |
| 3 | `${HOME}` | All fixed drives except the system drive |
| 4 | `/media` | |
| 5 | `/mnt` | |

On a Linux system the most easy way is to place everything into your home folder. Read access to the sources is sufficient, as the build works with a copy. The secrets and uploads folders need write access.

The result of a search is stored in the home folder in files like `cached_UPLOADDIR_ORCA_UPLOADS.nfo`. If you have moved a folder and the wrong one is used, delete these files.

These marker files are part of the ORCA sources:

| Marker file | Folder |
| :--- | :--- |
| `ORCA_MASTER.nfo` | Root folder of the ORCA sources |
| `ORCA_BUILDSCRIPTS_ANDROID.nfo` | Build scripts of ORCA for Android |
| `ORCA_BUILDSCRIPTS_DEBIAN.nfo` | Build scripts of ORCA for Linux |
| `SHARED_BUILDSCRIPTS_ANDROID.nfo` | Android build functions, used by ORCA and the Kivy showcase |
| `SHARED_BUILDSCRIPTS_LINUX.nfo` | Shared functions for all builds on Linux |
| `SHARED_BUILDSCRIPTS_WINDOWS.nfo` | Shared functions for all scripts on Windows |
| `SHOWCASE_BUILDSCRIPTS_ANDROID.nfo` | Build scripts of the Kivy showcase for Android (work in progress) |

## Secrets and signing

The secrets folder can contain these files. Except for the marker file, all of them are optional:

| File | Purpose |
| :--- | :--- |
| `ORCA_SECRETS.nfo` | The marker file (required) |
| `debug.keystore` | Key for the debug builds of the Android package |
| `release-key.keystore` | Key for release builds of the Android package, currently not in use |
| `secrets.sh` | Variables for the Android and Linux builds |

The Windows build currently does not use any secrets, but the folder with the marker file is required.

**The Android package is a debug build, which is signed with the debug key.** The first build creates this key and saves it as `debug.keystore` in the secrets folder. Keep this file: Android refuses to update an installed ORCA, if the new package is signed with another key.

The release key is never created automatically. The variables for it are set in `secrets.sh`:

```bash
export P4A_RELEASE_KEYSTORE_PASSWD="mypw"
export P4A_RELEASE_KEYALIAS_PASSWD="mypw"
export P4A_RELEASE_KEYALIAS="myalias"
export ANDROID_KEYSTORE_NAME="myname"
export ANDROID_KEYSTORE_ORGANISATION_UNIT="ORCA"
export ANDROID_KEYSTORE_ORGANISATION="ORCA"
export ANDROID_KEYSTORE_CITY="mylocation"
export ANDROID_KEYSTORE_REGION="myregion"
export ANDROID_KEYSTORE_COUNTRYCODE="mycountrycode"
```

## Publish a release

An ORCA version needs two GitHub releases: the repository (definitions, interfaces, scripts, ...) and the binaries. ORCA loads the repository of its own version, so the order is important:

1. Create and upload the repository of the new version with the repository manager in ORCA
2. Build the packages and test them
3. Run `publish/publish_github_release.ps1`. It uploads all packages of the current version from the uploads folder and stops, if the repository of this version is not online

The required environment variables (`ORCAGITHUBSERVER`, `ORCAGITHUBSERVERPATH`, `ORCAGITHUBTOKEN`) are described on the page "Development Environment" in the [wiki](https://github.com/thica/ORCA-Remote/wiki).

## Folder structure

| Folder | Content |
| :--- | :--- |
| `android/ORCA` | Build scripts of ORCA for Android, including the Buildozer configuration |
| `android/ORCA/p4a-recipes` | Own python-for-android recipes |
| `android/SHOWCASE` | Build scripts of the Kivy showcase for Android (work in progress) |
| `android/shared` | Installation of Buildozer, used by ORCA and the showcase |
| `debian/ORCA` | Build scripts of ORCA for Linux (PyInstaller and AppImage) |
| `windows/ORCA` | Build scripts of ORCA for Windows (PyInstaller and Inno Setup) |
| `publish` | Upload of the finished packages to GitHub |
| `shared_linux_functions` | Functions for all Linux scripts |
| `shared_windows_funcs` | Functions for all Windows PowerShell scripts |
| `osx`, `SaveGitHubActions` | Old files, currently not in use |

Scripts to install and debug ORCA on a device or an emulator are located in the folder `customdebugscripts` next to `custombuildscripts`.
