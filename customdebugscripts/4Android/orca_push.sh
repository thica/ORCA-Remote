#!/bin/bash
# Pushes changed python files into a debuggable ORCA installation, restarts the app and shows its log
# Usage:
#   orca_push.sh                      push all .py files changed since the last push to this device
#   orca_push.sh --all                push all .py files
#   orca_push.sh ORCA/utils/Path.py   push the given files (relative to SRC_ROOT_LINUX)
# Requirements: debug APK installed (see orca_install.sh), adb in PATH, orca_push.cfg and orca_common.sh next to this script
# Target device: DEVICE in orca_push.cfg, empty = connected real device, else running emulator
# (the emulator is not started on Linux, network devices are connected automatically)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/orca_common.sh"

PUSH_FILE()
{
  local FILE="${1#./}"
  echo "[Info] Pushing ${FILE}"
  RUN_ADB push "${FILE}" "${CFG_DEVICE_TMP}" >/dev/null || return 1
  RUN_ADB shell "run-as ${CFG_PACKAGE} sh -c 'mkdir -p \$(dirname ${CFG_APP_DIR}/${FILE}) && cp ${CFG_DEVICE_TMP} ${CFG_APP_DIR}/${FILE}'" || return 1
}

READ_CONFIG
CONNECT_DEVICE
STAMP_FILE="$(STAMP_FILE_FOR_DEVICE)"
cd "${CFG_SRC_ROOT_LINUX}" || { echo "[Error] Source root not found: ${CFG_SRC_ROOT_LINUX}"; exit 1; }

# Collect the files to push (no stamp file for this device yet: push all files)
if [ "$1" == "--all" ]; then
  mapfile -t FILES < <(find . -name "*.py" -not -path "*/__pycache__/*")
elif [ $# -gt 0 ]; then
  FILES=("$@")
elif [ -f "${STAMP_FILE}" ]; then
  mapfile -t FILES < <(find . -name "*.py" -not -path "*/__pycache__/*" -newer "${STAMP_FILE}")
else
  echo "[Info] First push to ${CFG_DEVICE}, pushing all files"
  mapfile -t FILES < <(find . -name "*.py" -not -path "*/__pycache__/*")
fi

# Verify the app directory, so we do not push into the void
if ! APP_CODE_PRESENT; then
  echo "[Error] ${CFG_APP_DIR}/main.py(c) not found in ${CFG_PACKAGE} on ${CFG_DEVICE}"
  echo "        Is the DEBUG APK installed (run-as does not work with release builds) and was ORCA started once?"
  echo "        Run orca_install.sh, or check with: adb -s ${CFG_DEVICE} shell run-as ${CFG_PACKAGE} ls -R files | head -50"
  exit 1
fi

if [ ${#FILES[@]} -eq 0 ]; then
  echo "[Info] No changed files, just restarting"
fi
for FILE in "${FILES[@]}"; do
  PUSH_FILE "${FILE}" || { echo "[Error] Push failed: ${FILE}"; exit 1; }
done
touch "${STAMP_FILE}"

# Restart ORCA and show its log
exec "${SCRIPT_DIR}/orca_run.sh"
