#!/bin/bash
# (Re)starts ORCA on the target device and shows the log of the ORCA process
# Usage: orca_run.sh [--attach]
#   --attach   do not restart ORCA, only show the log of the running ORCA process
# The log filter can be set with LOGCAT_FILTER in orca_push.cfg

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/orca_common.sh"

READ_CONFIG
CONNECT_DEVICE

if [ "$1" != "--attach" ]; then
  echo "[Info] Restarting ${CFG_PACKAGE} on ${CFG_DEVICE}"
  RUN_ADB shell am force-stop "${CFG_PACKAGE}"
  RUN_ADB logcat -c
  RUN_ADB shell am start -n "${CFG_PACKAGE}/${CFG_ACTIVITY}" >/dev/null
fi

# Wait for the ORCA process
WAITED=0
PID=""
until [ -n "${PID}" ]; do
  PID=$(RUN_ADB shell pidof -s "${CFG_PACKAGE}" 2>/dev/null | tr -d '\r')
  [ -n "${PID}" ] && break
  if [ ${WAITED} -ge "${CFG_START_WAIT:-15}" ]; then
    if [ "$1" == "--attach" ]; then
      echo "[Error] ORCA is not running on ${CFG_DEVICE}"
      exit 1
    fi
    echo "[Error] ORCA did not start within ${CFG_START_WAIT:-15} seconds, showing the full log"
    RUN_ADB logcat
    exit 1
  fi
  sleep 1
  WAITED=$((WAITED + 1))
done

echo "[Info] Showing log of ${CFG_PACKAGE} (pid ${PID}), stop with Ctrl+C"
# LOGCAT_FILTER is intentionally unquoted, it may contain several filter specs
RUN_ADB logcat --pid="${PID}" ${CFG_LOGCAT_FILTER}
