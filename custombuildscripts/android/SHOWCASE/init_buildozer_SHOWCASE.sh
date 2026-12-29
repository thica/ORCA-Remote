#!/bin/bash
# last tested on Ubuntu 24.4 on WSL from Scratch
# set -x
# read -p "Press [Enter] key to continue"

printf '\033[8;40;300t'
export Builddir="BUILDDIR"
export SOURCES="SHOWCASE"
export PROJECT="${SOURCES}""_ANDROID"
export LOGFILE=${HOME}/logfile_${PROJECT}.txt
source "${SHARED_BUILDSCRIPTS_LINUX}/sharedfuncs.sh"
INIT_SYSTEM
INIT_LOGFILE "Compile ${SOURCES}"
# just to activate sudo
${SUDO}ls > /dev/null
STARTTIMER
SET_RELATIVE_PATHES "${Builddir}" "${PROJECT}" "${SOURCES}"
FINDFOLDER "${SOURCES}_UPLOADS.nfo" UPLOADDIR "${SOURCES} Uploads"
source "${PROJECT_BUILDSCRIPTS}/buildfuncs_${SOURCES}.sh"

# to pass it to buildzoer (We use system vars instead of hardcoded pathes in buildozer.spec
export APP_SOURCE_DIR=${TARGETDIR}
export APP_PRESPLASH_FILENAME="${PROJECT_BUILDSCRIPTS}/presplash_${SOURCES}.jpg"
export APP_ICON_FILENAME="${PROJECT_BUILDSCRIPTS}/icon_${SOURCES}.png"

CHECK_FIRSTRUN "${BUILDDIR}/bin"
FINDFOLDER "SHARED_BUILDSCRIPTS_ANDROID.nfo" SHARED_BUILDSCRIPTS_ANDROID "Shared Build Scripts Android"
source "${SHARED_BUILDSCRIPTS_ANDROID}/install_buildozer_core.sh"
if [ "${FROMSCRATCH}" == "1" ]; then
  INSTALL_BUILDOZER_CORE
  BUILDOZER_ADD_PROJECTPACKAGES
else
  PYTHON_ACTIVATE_VENV ""
fi
BUILDOZER_PATCH_BUILDTOOLS
BUILDOZER_SET_PIP_CONSTRAINTS
INSTALL_KEYSTORE
PREPARE_SOURCES
COPY_FILE ${PROJECT_BUILDSCRIPTS}/buildozer_${SOURCES}.spec ${BUILDDIR}/buildozer.spec "Copy buildozer.spec"
DELETEOLDBUILDS ${BUILDDIR} "*.apk *.aab *.apks"
RUN_BUILDOZER
SAVE_DEBUG_KEYSTORE
PYTHON_DEACTIVATE_VENV
ANDROID_FINDNEWBUILDS
PREPARE_BINARIES
ENDTIMER
ECHO "Done/Finished"
