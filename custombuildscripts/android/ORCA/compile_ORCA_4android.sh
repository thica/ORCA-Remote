#!/bin/bash

echo "[ Info ] Compiling ORCA for Android (compile_ORCA_4android.sh) (we are now on Lixux)"
SCRIPT="${BASH_SOURCE[0]}"
SCRIPTDIR="$(cd "$(dirname "$SCRIPT")" && pwd)"

# we try to find the location of the findfolder.sh file
# Locate findfolder.sh and source it, so that the function FINDFOLDER is available.
# 1. If SHARED_BUILDSCRIPTS_LINUX is set and contains findfolder.sh, use that file.
# 2. If that is not set, not found or cannot be sourced, search the known locations.
# 3. If FINDFOLDER is still not available, abort with an error.
if [ -n "$SHARED_BUILDSCRIPTS_LINUX" ]; then
    if [ -f "$SHARED_BUILDSCRIPTS_LINUX/findfolder.sh" ]; then
        echo "[ Info ] Using findfolder.sh from SHARED_BUILDSCRIPTS_LINUX: $SHARED_BUILDSCRIPTS_LINUX"
        source "$SHARED_BUILDSCRIPTS_LINUX/findfolder.sh"
    else
        echo "[ Warning ] SHARED_BUILDSCRIPTS_LINUX is set but contains no findfolder.sh: $SHARED_BUILDSCRIPTS_LINUX, searching"
    fi
else
    echo "[ Info ] SHARED_BUILDSCRIPTS_LINUX is not set, searching for findfolder.sh"
fi

# Fallback: search only if FINDFOLDER is not available yet
if ! declare -F FINDFOLDER >/dev/null; then
    for d in "$SCRIPTDIR" "$PWD" "$SCRIPTDIR/.." \
             "$SCRIPTDIR/../shared_linux_functions" \
             "$SCRIPTDIR/../../shared_linux_functions" \
             "$SCRIPTDIR/../../../shared_linux_functions" \
             "$HOME/shared_linux_functions" \
             "$ORCA_PREPARE_SRC_DIR" \
             "$ORCA_PREPARE_SRC_DIR/.." \
             "$ORCA_PREPARE_SRC_DIR/../shared_linux_functions" \
             "$ORCA_PREPARE_SRC_DIR/../../shared_linux_functions" \
             "$ORCA_PREPARE_SRC_DIR/../../../shared_linux_functions" \
             "$HOME/ORCA_COPY_OF_SOURCES/custombuildscripts/shared_linux_functions"
    do
        echo "[ Info ] Looking for findfolder.sh in $d"
        [ -f "$d/findfolder.sh" ] && source "$d/findfolder.sh" && break
    done
fi

# Last check: without FINDFOLDER the script cannot continue
declare -F FINDFOLDER >/dev/null || { echo "[ Error ] findfolder.sh not found, aborting!"; exit 1; }

echo "[ Info ] $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')"
FINDFOLDER "ORCA_MASTER.nfo" MASTERDIR "Orca Sources"
FINDFOLDER "ORCA_BUILDSCRIPTS_ANDROID.nfo" PROJECT_BUILDSCRIPTS "Orca Build Scripts Android"
FINDFOLDER "SHARED_BUILDSCRIPTS_LINUX.nfo" SHARED_BUILDSCRIPTS_LINUX "Shared Build Scripts LINUX"

# this is the real build script
source "$PROJECT_BUILDSCRIPTS/init_buildozer_ORCA.sh"


