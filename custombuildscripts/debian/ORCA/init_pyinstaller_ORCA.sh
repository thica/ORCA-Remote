#!/bin/bash
printf '\033[8;40;300t'
export Builddir="BUILDDIR"
export SOURCES="ORCA"
export PROJECT="${SOURCES}""_DEBIAN"
export LOGFILE=${HOME}/logfile_${PROJECT}.txt
source "${SHARED_BUILDSCRIPTS_LINUX}/sharedfuncs.sh"
INIT_SYSTEM
INIT_LOGFILE "Compile ${SOURCES}"
# just to activate sudo
${SUDO}ls > /dev/null
STARTTIMER
UPDATE_SYSTEM
SET_RELATIVE_PATHES "${Builddir}" "${PROJECT}" "${SOURCES}"
FINDFOLDER "${SOURCES}_SECRETS.nfo" SECRETSDIR "${SOURCES} Secrets"
FINDFOLDER "${SOURCES}_SNAPSHOTS.nfo" SNAPSHOTDIR "${SOURCES} Snapshots"
FINDFOLDER "${SOURCES}_UPLOADS.nfo" UPLOADDIR "${SOURCES} Uploads"
source "${PROJECT_BUILDSCRIPTS}/buildfuncs_${SOURCES}.sh"

SCRIPT="${BASH_SOURCE[0]}"
ECHO "${grey_italic}Loading $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')${end}"

# to pass it to buildzoer (We use system vars instead of hardcoded pathes in buildozer.spec
export APP_SOURCE_DIR=${TARGETDIR}
export APP_PRESPLASH_FILENAME="${PROJECT_BUILDSCRIPTS}/presplash_${SOURCES}.jpg"
export APP_ICON_FILENAME="${PROJECT_BUILDSCRIPTS}/icon_${SOURCES}.png"
READ_SECRETS
CHECK_FIRSTRUN "${BUILDDIR}/ORCA.AppDir"
if [ "${FROMSCRATCH}" == "1" ]; then
  source "${PROJECT_BUILDSCRIPTS}/install_pyinstaller_core.sh"
  INSTALL_PYINSTALLER_CORE
  PYINSTALLER_ADD_PROJECTPACKAGES
else
  PYTHON_ACTIVATE_VENV ""
fi

# INSTALL_KEYSTORE
PREPARE_SOURCES

ECHO "Copy debian.spec file to target folder (root)"
COPY_FILE "${PROJECT_BUILDSCRIPTS}/debian.spec" "${BUILDDIR}/debian.spec"

ECHO Delete __pychache__ folder those might confuse pyinstaller
cd "${TARGETDIR}"
python3 -c "import pathlib; [p.rmdir() for p in pathlib.Path('.').rglob('__pycache__')]"

ECHO Run PyInstaller
cd "${BUILDDIR}"
# python3 -B -m PyInstaller --clean --paths ~/.local/lib/python3.7/site-packages --icon="${SOURCEDIR}/custombuildscripts/debian/OrcaLogo.ico" debian.spec
# python3 -B -m PyInstaller --clean debian.spec
RUN_PYINSTALLER
# python3 -B -m PyInstaller --noconfirm --clean debian.spec
DELETEOLDBUILDS ${BUILDDIR} "*.apk *.aab *.apks"
PYTHON_DEACTIVATE_VENV
LINUX_FINDNEWBUILDS
PREPARE_BINARIES
ENDTIMER
ECHO "Done/Finished"
