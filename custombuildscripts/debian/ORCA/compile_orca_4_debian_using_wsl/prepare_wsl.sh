#!/bin/bash
set -e


# Source directory: passed as argument by the .bat file,
# otherwise the folder of this script (when run directly at its original location)
SRC_DIR="${1:-$(dirname "$(readlink -f "$0")")}"
echo ""
echo "[ INFO ] Were are on LINUX! Source dir: $SRC_DIR"

# Locations relative to this script (compile_orca_4_debian_using_wsl lives in debian/ORCA)
ORCA_SCRIPT="$(readlink -m "$SRC_DIR/../compile_ORCA_4debian.sh")"


# Make the original paths (WSL view) available to the copied scripts
export ORCA_PREPARE_SRC_DIR="$SRC_DIR"
# export ORCA_SCRIPTS_SRC_DIR="$(dirname "$ORCA_SCRIPT")"
# export SHOWCASE_SCRIPTS_SRC_DIR="$(dirname "$SHOWCASE_SCRIPT")"

# Persist for future shells in ~/.bashrc (the block is replaced, not duplicated)
BASHRC=~/.bashrc
touch "$BASHRC"
sed -i '/^# BEGIN ORCA build paths$/,/^# END ORCA build paths$/d' "$BASHRC"
{
    echo '# BEGIN ORCA build paths'
    printf 'export ORCA_PREPARE_SRC_DIR=%q\n'       "$ORCA_PREPARE_SRC_DIR"
#    printf 'export ORCA_SCRIPTS_SRC_DIR=%q\n'       "$ORCA_SCRIPTS_SRC_DIR"
#    printf 'export SHOWCASE_SCRIPTS_SRC_DIR=%q\n'   "$SHOWCASE_SCRIPTS_SRC_DIR"
    echo '# END ORCA build paths'
} >> "$BASHRC"
echo "[ Info ] Paths exported and written to $BASHRC"

# Copy the build scripts to the home directory, fix line endings, make executable.
# This is the FALLBACK path. Normally the PowerShell helper (WSL_CopyBuildScript in
# wsl_helper.ps1) has already copied the build script to ~ before this script starts.
# A file that is already in ~ is not copied again. If this script is started directly
# (without the helper), the copy happens here as before.
for f in "$ORCA_SCRIPT"; do
    target=~/"$(basename "$f")"

    if [ -f "$target" ]; then
        echo "[ Info ] $(basename "$f") is already in ~, skipping copy"
        continue
    fi

    # Only checked when a copy is actually needed
    if [ ! -f "$f" ]; then
        echo "ERROR: $f not found" >&2
        exit 1
    fi
    echo "[ Info ] Copying $f"
    cp "$f" "$target"
    sed -i 's/\r$//' "$target"
    chmod +x "$target"
done

cd ~
# either, if defined, the script defined in WSL_BUILDSCRIPT, or as fallback -./compile_ORCA_4android.sh'
# Run the script named in WSL_BUILDSCRIPT (file name only, located in ~),
# or compile_ORCA_4android.sh if the variable is not set
BUILD_SCRIPT="${WSL_BUILDSCRIPT:-compile_ORCA_4debian.sh}"
if [ ! -x "./$BUILD_SCRIPT" ]; then
    echo "ERROR: ~/$BUILD_SCRIPT not found or not executable" >&2
    exit 1
fi
"./$BUILD_SCRIPT"