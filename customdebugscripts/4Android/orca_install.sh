#!/bin/bash
# Installs the ORCA debug APK on the target device and prepares it for orca_push
# Usage: orca_install.sh [--clean] [--nostart] [apk_file_or_folder]
#   --clean     uninstall ORCA first (removes all app data, required if the signing key changed)
#   --nostart   only install, do not start ORCA
#   default APK: newest *.apk in APK_DIR_LINUX from orca_push.cfg
# Without --nostart: starts ORCA once (p4a unpacks the code), then runs orca_push.sh (pushes all files)

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/orca_common.sh"

CLEAN=""
NOSTART=""
APK_SRC=""
EXTRACT_TIMEOUT=90

for ARG in "$@"; do
  case "${ARG}" in
    --clean)   CLEAN=1 ;;
    --nostart) NOSTART=1 ;;
    *)         APK_SRC="${ARG}" ;;
  esac
done

READ_CONFIG
[ -n "${APK_SRC}" ] || APK_SRC="${CFG_APK_DIR_LINUX}"
if [ -z "${APK_SRC}" ]; then
  echo "[Error] No APK given and APK_DIR_LINUX is not set in orca_push.cfg"
  exit 1
elif [ -d "${APK_SRC}" ]; then
  APK=$(ls -t "${APK_SRC}"/*.apk 2>/dev/null | head -n 1)
  [ -n "${APK}" ] || { echo "[Error] No APK found in ${APK_SRC}"; exit 1; }
elif [ -f "${APK_SRC}" ]; then
  APK="${APK_SRC}"
else
  echo "[Error] APK not found: ${APK_SRC}"
  exit 1
fi

CONNECT_DEVICE

if [ -n "${CLEAN}" ]; then
  echo "[Info] Uninstalling ${CFG_PACKAGE} from ${CFG_DEVICE}"
  RUN_ADB uninstall "${CFG_PACKAGE}" >/dev/null 2>&1
fi

echo "[Info] Installing ${APK}"
echo "       on ${CFG_DEVICE}"
OUTPUT=$(RUN_ADB install -r "${APK}" 2>&1)
if ! grep -q "Success" <<< "${OUTPUT}"; then
  echo "[Error] Installation failed:"
  echo "${OUTPUT}"
  grep -q "INSTALL_FAILED_UPDATE_INCOMPATIBLE" <<< "${OUTPUT}" && echo "        Signing key changed: run again with --clean (removes the app data)"
  grep -q "INSTALL_FAILED_NO_MATCHING_ABIS" <<< "${OUTPUT}" && echo "        APK architecture does not match the device: build with the 'emu' profile (x86_64) for the emulator"
  exit 1
fi
echo "[OK] Installed"

# The installed code replaces everything pushed before, so the next push has to push all files
rm -f "$(STAMP_FILE_FOR_DEVICE)"

if [ -n "${NOSTART}" ]; then
  echo "[OK] ORCA installed, not started"
  exit 0
fi

# Start ORCA once, so p4a unpacks the python code into the app folder
echo "[Info] Starting ORCA once to unpack the code"
RUN_ADB shell am force-stop "${CFG_PACKAGE}"
RUN_ADB shell am start -n "${CFG_PACKAGE}/${CFG_ACTIVITY}" >/dev/null
WAITED=0
until APP_CODE_PRESENT; do
  if [ ${WAITED} -ge ${EXTRACT_TIMEOUT} ]; then
    echo "[Error] Code was not unpacked to ${CFG_APP_DIR} within ${EXTRACT_TIMEOUT} seconds"
    echo "        Check with: adb -s ${CFG_DEVICE} shell run-as ${CFG_PACKAGE} ls -R files | head -50"
    exit 1
  fi
  sleep 2
  WAITED=$((WAITED + 2))
done
echo "[OK] Code unpacked"
RUN_ADB shell am force-stop "${CFG_PACKAGE}"

# Push all current sources, restart ORCA and show the log
exec "${SCRIPT_DIR}/orca_push.sh"
