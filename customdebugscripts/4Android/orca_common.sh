#!/bin/bash
# Shared functions for the ORCA debug scripts on Linux (sourced by orca_push.sh and orca_install.sh)
# Reads orca_push.cfg (next to this file) and selects/connects the target device

COMMON_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CFG_FILE="${COMMON_DIR}/orca_push.cfg"

READ_CONFIG()
{
  local KEY VALUE
  [ -f "${CFG_FILE}" ] || { echo "[Error] Config not found: ${CFG_FILE}"; exit 1; }
  while IFS='=' read -r KEY VALUE; do
    KEY="${KEY//$'\r'/}"
    VALUE="${VALUE//$'\r'/}"
    [[ -z "${KEY}" || "${KEY}" == \#* ]] && continue
    VALUE="${VALUE/#\~/$HOME}"
    printf -v "CFG_${KEY}" '%s' "${VALUE}"
  done < "${CFG_FILE}"
}

RUN_ADB()
{
  adb -s "${CFG_DEVICE}" "$@"
}

GET_STATE()
{
  RUN_ADB get-state 2>/dev/null | tr -d '\r'
}

STAMP_FILE_FOR_DEVICE()
{
  # One stamp file per device, ':' is not allowed in file names on Windows (shared folders)
  echo "${COMMON_DIR}/orca_push_linux_${CFG_DEVICE//:/_}.stamp"
}

SELECT_DEVICE()
{
  # Automatic mode (DEVICE empty): connected real device, else running emulator
  local SERIAL STATE
  local REAL=() EMU="" UNAUTH=""
  adb start-server >/dev/null 2>&1
  while read -r SERIAL STATE; do
    case "${STATE}" in
      device)
        if [[ "${SERIAL}" == emulator-* ]]; then EMU="${SERIAL}"; else REAL+=("${SERIAL}"); fi ;;
      unauthorized)
        UNAUTH="${SERIAL}" ;;
    esac
  done < <(adb devices 2>/dev/null | tr -d '\r')

  if [ ${#REAL[@]} -gt 1 ]; then
    echo "[Error] More than one real device connected: ${REAL[*]}"
    echo "        Disconnect one or set DEVICE in orca_push.cfg"
    exit 1
  elif [ ${#REAL[@]} -eq 1 ]; then
    CFG_DEVICE="${REAL[0]}"
    echo "[Info] Using connected device ${CFG_DEVICE}"
  elif [ -n "${EMU}" ]; then
    CFG_DEVICE="${EMU}"
    echo "[Info] Using running emulator ${CFG_DEVICE}"
  elif [ -n "${UNAUTH}" ]; then
    echo "[Error] Device ${UNAUTH} is connected but not authorized"
    echo "        Accept the 'Allow USB debugging' prompt on the device and try again"
    exit 1
  else
    echo "[Error] No device connected and no emulator running"
    exit 1
  fi
}

CONNECT_DEVICE()
{
  # Makes sure DEVICE is connected and has finished booting
  local STATE WAITED=0
  if [ -z "${CFG_DEVICE}" ]; then
    SELECT_DEVICE
  fi
  STATE=$(GET_STATE)
  if [ "${STATE}" != "device" ]; then
    if [[ "${CFG_DEVICE}" == emulator-* ]]; then
      echo "[Error] Emulator ${CFG_DEVICE} is not running, please start it first"
      exit 1
    elif [[ "${CFG_DEVICE}" == *:* ]]; then
      echo "[Info] Connecting to ${CFG_DEVICE}"
      adb connect "${CFG_DEVICE}"
      STATE=$(GET_STATE)
      if [ "${STATE}" != "device" ]; then
        echo "[Error] Could not connect to ${CFG_DEVICE} (state: ${STATE})"
        echo "        Wireless debugging enabled? Pairing done (adb pair)? Prompt on the device accepted?"
        exit 1
      fi
    else
      echo "[Error] USB device ${CFG_DEVICE} is not available (state: ${STATE}), check: adb devices"
      exit 1
    fi
  fi

  until [ "$(RUN_ADB shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == "1" ]; do
    if [ ${WAITED} -ge "${CFG_BOOT_TIMEOUT:-180}" ]; then
      echo "[Error] ${CFG_DEVICE} did not finish booting within ${CFG_BOOT_TIMEOUT:-180} seconds"
      exit 1
    fi
    sleep 2
    WAITED=$((WAITED + 2))
  done

  # Wake up the screen and dismiss the (swipe) lock screen, otherwise the device stays black
  RUN_ADB shell input keyevent KEYCODE_WAKEUP >/dev/null 2>&1
  RUN_ADB shell wm dismiss-keyguard >/dev/null 2>&1
  # Emulator only: keep the screen on (not on real devices, as this changes a persistent setting)
  [[ "${CFG_DEVICE}" == emulator-* ]] && RUN_ADB shell svc power stayon true >/dev/null 2>&1
  echo "[OK] ${CFG_DEVICE} is ready"
}

APP_CODE_PRESENT()
{
  # Returns 0, if p4a has unpacked the python code into APP_DIR
  RUN_ADB shell "run-as ${CFG_PACKAGE} ls ${CFG_APP_DIR}" 2>/dev/null | grep -q "^main\.py"
}
