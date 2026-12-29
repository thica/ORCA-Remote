#!/bin/bash

# set -x

function PREPARE_SOURCES()
{
    cd "${HOME}"
    # Source Folder
    VAR_SOURCE="${SOURCEDIR}/src"

    # ECHO "Copy from ${MASTERDIR}/src to ${VAR_SOURCE}"
    COPY_SOURCES "${SOURCEDIR}"
    # ECHO "Removing work-copy of sources in ${TARGETDIR}"
    REMOVE_FOLDER "${TARGETDIR}" "SILENT"
    CREATE_FOLDER "${TARGETDIR}" "SILENT"

    ECHO_PROGRESS "Create work-copy of sources in ${TARGETDIR} from ${VAR_SOURCE}" "NOLF"
    cp -L -f "${VAR_SOURCE}"/*.py "${TARGETDIR}/"
    if [ "$?" -ne "0" ]; then
      ECHO "Copy sources failed (*.py)"
      exit 1
    fi
    cp -L -f "${VAR_SOURCE}"/*.txt "${TARGETDIR}/"
    if [ "$?" -ne "0" ]; then
      ECHO "Copy sources failed (*.txt)"
      exit 1
    fi
    cp -L -f -R "${VAR_SOURCE}"/languages "${TARGETDIR}/"
    if [ "$?" -ne "0" ]; then
      ECHO "Copy sources languages failed"
      exit 1
    fi
    cp -L -f -R "${VAR_SOURCE}"/ORCA "${TARGETDIR}"
    if [ "$?" -ne "0" ]; then
      ECHO "Copy sources subs failed"
      exit 1
    fi
    find ${TARGETDIR}/. -name "*.ini" -type f -delete
    mkdir -p "${TARGETDIR}"/actions
    cp -L -f "${VAR_SOURCE}"/actions/actionsfallback.xml "${TARGETDIR}"/actions
    if [ "$?" -ne "0" ]; then
      ECHO "Copy actions subs failed"
      exit 1
    fi
    ECHO_OK "Created work-copy of sources in ${TARGETDIR} from ${VAR_SOURCE}"

    ECHO_PROGRESS "Looking for Version in ${TARGETDIR}/ORCA/App.py" "NOLF"
    fil="${TARGETDIR}/ORCA/App.py"
    if [ -f $fil ]
    then
      #read through the file looking for the word self.fVersion=
      while read line
      do
        echo $line | grep -q self.sVersion= >/dev/null
        if [ $? == 0 ]; then
        varORCAVERSIONFILE=`echo $line  | cut -d = -f2 | cut -d : -f1`
        break
        fi
      done < $fil
    fi

    varORCAVERSIONFILE=`echo ${varORCAVERSIONFILE} | tr -d "\n"`
    varORCAVERSIONFILE=`echo ${varORCAVERSIONFILE} | tr -d "\r"`
    varORCAVERSIONFILE="${varORCAVERSIONFILE%\"}"
    export varORCAVERSION="${varORCAVERSIONFILE#\"}"

     if ! [ -z ${varORCAVERSION} ]; then
      ECHO_OK "${SOURCES}: Version found in ${TARGETDIR}/ORCA/App.py: [${varORCAVERSION}]"
    else
      ECHO_ERROR "No Version found in ${TARGETDIR}/ORCA/App.py"
      exit 1
    fi

    ECHO_PROGRESS "Looking for Branch in ${TARGETDIR}/ORCA/App.py" "NOLF"

    if [ -f $fil ]
    then
      #read through the file looking for the word self.sBranch=
      while read line
      do
        echo $line | grep -q self.sBranch= >/dev/null
        if [ $? == 0 ]; then
        varORCABRANCH=`echo $line  | cut -d = -f2 | cut -d : -f1`
        break
        fi
      done < $fil
    fi

    varORCABRANCH=`echo $varORCABRANCH | tr -d "\n"`
    varORCABRANCH=`echo $varORCABRANCH | tr -d "\r"`
    varORCABRANCH="${varORCABRANCH%\"}"
    export varORCABRANCH="${varORCABRANCH#\"}"

    if ! [ -z ${varORCABRANCH} ]; then
      ECHO_OK "${SOURCES}: Branch found in ${TARGETDIR}/ORCA/App.py: [${varORCABRANCH}]"
    else
      ECHO_ERROR "No Banch found in ${TARGETDIR}/ORCA/App.py:"
      exit 1
    fi

    #set -x verbose #echo on

    # Target Path on Android (must contain 2 dots ?)
    varDOMAIN="org.orca.orcaremote"
    # Title
    varAPPNAME1="ORCA Open Remote Control Application"
    # Automatic Created Filename, blanks excluded
    varAPPNAME2="ORCAOpenRemoteControlApplication"
    #varname for final package
    export varAPPNAME4="ORCARemoteControl"
    #filename prefix for final zip
    varAPPNAME3=orca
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
  ECHO_PROGRESS "Create local copy of Master (${MASTERDIR} to ${COPY_SOURCES_TARGETDIR})" "NOLF"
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

ANDROID_CREATE_MANIFEST_EXTRAS()
{
  # Creates the extra attributes for the <application> tag of AndroidManifest.xml
  # Required for legacy external storage access on Android 10
  local FN_EXTRA="${BUILDDIR}/extra_manifest_application_arguments.xml"

  ECHO_PROGRESS "Adjusting Manifest ....." "NOLF"
  printf '%s\n' 'android:requestLegacyExternalStorage="true"' > "${FN_EXTRA}"
  if [ -f "${FN_EXTRA}" ]; then
    ECHO_OK "Adjusting Manifest (extra application arguments)"
  else
    ECHO_ERROR "Adjusting Manifest: unable to create ${FN_EXTRA}"
    exit 1
  fi
}

ANDROID_CHECK_MANIFEST()
{
  # Verifies that the required entries made it into the generated manifest
  local FN_MANIFEST
  local ENTRY
  local MISSING=0
  FN_MANIFEST=$(find "${BUILDDIR}/.buildozer/android/platform/" -path "*/dists/*" -name "AndroidManifest.xml" -print -quit)

  if [ -z "${FN_MANIFEST}" ]; then
    ECHO_WARNING "No AndroidManifest.xml found"
    return
  fi

  ECHO_PROGRESS "Checking Manifest ....." "NOLF"
  for ENTRY in 'requestLegacyExternalStorage="true"' 'android.permission.MANAGE_EXTERNAL_STORAGE'; do
    if ! grep -q "${ENTRY}" "${FN_MANIFEST}"; then
      ECHO_WARNING "Manifest misses ${ENTRY} (${FN_MANIFEST})"
      MISSING=1
    fi
  done
  if [ ${MISSING} -eq 0 ]; then
    ECHO_OK "Checking Manifest"
  fi
}