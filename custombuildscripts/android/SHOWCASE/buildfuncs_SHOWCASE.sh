#!/bin/bash

# set -x

function PREPARE_SOURCES()
{
    cd "${HOME}"

    ECHO "Preparing sources ...."

    # Source Folder
    VAR_SOURCE="${SOURCEDIR}"

    # ECHO "Copy from ${MASTERDIR}/src to ${VAR_SOURCE}"
    COPY_SOURCES "${SOURCEDIR}"
    # ECHO "Removing work-copy of sources in ${TARGETDIR}"
    REMOVE_FOLDER "${TARGETDIR}" "SILENT"
    CREATE_FOLDER "${TARGETDIR}" "SILENT"

    ECHO "Create work-copy of sources in ${TARGETDIR} from ${VAR_SOURCE}" "NOLF"
    cp -L -f "${VAR_SOURCE}"/*.py "${TARGETDIR}/"
    if [ "$?" -ne "0" ]; then
      ECHO "Copy sources failed (*.py)"
      exit 1
    fi
     ECHO_OK "Created work-copy of sources in ${TARGETDIR} from ${VAR_SOURCE}"


    # Target Path on Android (must contain 2 dots ?)
    varDOMAIN="org.orca.showcase"
    # Title
    varAPPNAME1="Kivy Showcase"
    # Automatic Created Filename, blanks excluded
    varAPPNAME2="KivyShowcase"
    #varname for final package
    export varAPPNAME4="KivyShowcase"
    #filename prefix for final zip
    varAPPNAME3=Showcase
}

function PREPARE_BINARIES()
{
    ECHO "Finalize Binary...."
    if [[ -d "${UPLOADDIR}" ]]; then
     COPY_FILE "${BUILD_APK}" "${UPLOADDIR}/${varAPPNAME4}_${varORCABRANCH}_${varORCAVERSION}_android.apk" "Copy APK"
     # a debug build creates no AAB
     if [[ -n "${BUILD_AAB}" ]]; then
       COPY_FILE "${BUILD_AAB}" "${UPLOADDIR}/${varAPPNAME4}_${varORCABRANCH}_${varORCAVERSION}_android.aab" "Copy AAB"
     fi
    fi
}

function COPY_SOURCES()
{
  COPY_SOURCES_TARGETDIR=$1
  ECHO "Create local copy of Master (${MASTERDIR} to ${COPY_SOURCES_TARGETDIR})" "NOLF"
  REMOVE_FOLDER "${COPY_SOURCES_TARGETDIR}" "SILENT"
  rsync -ravz --no-g --exclude '.git' --exclude '__pycache*' --exclude 'tvlogos*' --exclude 'docs' --exclude 'PyCharm Project*' ${MASTERDIR}/. "${COPY_SOURCES_TARGETDIR}" >> "${LOGFILE}"
  if [ $? -eq 0 ]; then
    ECHO_OK "Created local copy of Master (${MASTERDIR} to ${COPY_SOURCES_TARGETDIR})"
  else
    ECHO_ERROR "Create local copy of Master (${MASTERDIR} to ${COPY_SOURCES_TARGETDIR})"
    exit 1
  fi
}

function BUILDOZER_ADD_PROJECTPACKAGES()
{
  #nothimg to do here, but do not delete it
  i=0
}