#!/bin/bash

#!/bin/bash

echo "[ Info ] Compiling SHOWCASE for Debian"
SCRIPT="${BASH_SOURCE[0]}"
SCRIPTDIR="$(cd "$(dirname "$SCRIPT")" && pwd)"

for d in "$SCRIPTDIR" "$PWD" "$SCRIPTDIR/.." \
         "$SCRIPTDIR/../shared_linux_functions" \
         "$SCRIPTDIR/../../shared_linux_functions" \
         "$SCRIPTDIR/../../../shared_linux_functions" \
         "$HOME/shared_linux_functions" \
         "$ORCA_PREPARE_SRC_DIR" \
         "$ORCA_PREPARE_SRC_DIR/.." \
         "$ORCA_PREPARE_SRC_DIR/../shared_linux_functions" \
         "$ORCA_PREPARE_SRC_DIR/../../shared_linux_functions" \
         "$ORCA_PREPARE_SRC_DIR/../../../shared_linux_functions"
do
    [ -f "$d/findfolder.sh" ] && source "$d/findfolder.sh" && break
done
declare -F FINDFOLDER >/dev/null || { echo "[Error] findfolder.sh not found, aborting!"; exit 1; }

echo "[ Info ] $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')"
FINDFOLDER "SHOWCASE_MASTER.nfo" MASTERDIR "Showcase Sources"
FINDFOLDER "SHOWCASE_BUILDSCRIPTS_ANDROID.nfo" PROJECT_BUILDSCRIPTS "Showcase Build Scripts Android"
FINDFOLDER "SHARED_BUILDSCRIPTS_LINUX.nfo" SHARED_BUILDSCRIPTS_LINUX "Shared Build Scripts LINUX"

source "$PROJECT_BUILDSCRIPTS/init_buildozer_SHOWCASE.sh"


