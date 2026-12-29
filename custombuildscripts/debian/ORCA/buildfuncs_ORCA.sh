#!/bin/bash

# set -x

SCRIPT="${BASH_SOURCE[0]}"
ECHO "${grey_italic}Loading $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')${end}"

function PREPARE_SOURCES()
{
    cd "${HOME}"

    ECHO "Preparing sources ...."
    # Source Folder
    VAR_SOURCE="${SOURCEDIR}/src"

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

    ECHO "Looking for Version in ${TARGETDIR}/ORCA/App.py" "NOLF"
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

    ECHO "Looking for Branch in ${TARGETDIR}/ORCA/App.py" "NOLF"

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

# Downloads appimagetool and verifies that the result is really an ELF binary (not an HTML error page)
LINUX_GETAPPIMAGETOOL()
{
  local tool="${BUILDDIR}/appimagetool-x86_64.AppImage"
  local url="https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-x86_64.AppImage"

  # A previously downloaded file that is not an ELF binary is removed
  if [ -f "${tool}" ] && [ "$(head -c 4 "${tool}" | tail -c 3)" != "ELF" ]; then
    ECHO_WARNING "Existing appimagetool is not a valid binary, removing it"
    rm -f "${tool}"
  fi

  if [ ! -f "${tool}" ]; then
    ECHO_INFO "Downloading appimagetool"
    curl --fail --location --retry 3 --output "${tool}" "${url}"
    if [ "$(head -c 4 "${tool}" | tail -c 3)" != "ELF" ]; then
      ECHO_ERROR "Downloaded appimagetool is not a valid binary (check network or URL)"
      rm -f "${tool}"
      return 1
    fi
  fi

  chmod +x "${tool}"
  export APPIMAGETOOL="${tool}"
}

RUN_APPIMAGETOOL()
{
  ECHO_PROGRESS "Run appimagetool" "NOLF"

  local RC

  if [ "${FROMSCRATCH}" == "1" ]; then
    ARCH=x86_64 "${APPIMAGE_TOOL}" --appimage-extract-and-run "${APP_DIR}" "${OUTPUT_APPIMAGE}" 2>&1 | tee -a "${LOGFILE}"
    RC=${PIPESTATUS[0]}
  else
    ARCH=x86_64 "${APPIMAGE_TOOL}" --appimage-extract-and-run "${APP_DIR}" "${OUTPUT_APPIMAGE}" >> "${LOGFILE}" 2>&1
    RC=$?
  fi

  if [ ${RC} -ne 0 ]; then
    ECHO_ERROR "appimagetool Failed"
    exit 1
  fi
  ECHO_OK "Run appimagetool"
}

function PREPARE_BINARIES()
{
    # Derive the PyInstaller output folder directly from BUILD_BIN
    local DIST_DIR="$(dirname "${BUILD_BIN}")"
    local BIN_NAME="$(basename "${BUILD_BIN}")"
    local APP_DIR="${BUILDDIR}/ORCA.AppDir"
    local ICON_SOURCE="${MASTERDIR}/custombuildscripts/debian/ORCA/ORCA.png"
    local APPIMAGE_TOOL="${BUILDDIR}/appimagetool-x86_64.AppImage"
    local OUTPUT_APPIMAGE="${BUILDDIR}/${varAPPNAME4}_${varORCABRANCH}_${varORCAVERSION}_debian_x86_64.AppImage"

    # Clean previous AppDir build
    REMOVE_FOLDER "${APP_DIR}"
    CREATE_FOLDER "${APP_DIR}"
    CREATE_FOLDER "${APP_DIR}/usr"
    CREATE_FOLDER "${APP_DIR}/usr/bin"

    ECHO "Preparing AppImage for Debian-Linux ..."
    LINUX_GETAPPIMAGETOOL

    ECHO "Copy PyInstaller output into AppDir: ${DIST_DIR}/* to ${APP_DIR}/usr/bin/"
    # Copy PyInstaller output into AppDir
    cp -a "${DIST_DIR}"/* "${APP_DIR}/usr/bin/"

    ECHO "Create AppRun entry point script"
    cat << EOF > "${APP_DIR}/AppRun"
#!/bin/bash
HERE="\$(dirname "\$(readlink -f "\${0}")")"
export PATH="\${HERE}/usr/bin:\${PATH}"
cd "\${HERE}/usr/bin"
exec "\${HERE}/usr/bin/${BIN_NAME}" "\$@"
EOF
    chmod +x "${APP_DIR}/AppRun"

    # Create .desktop file required by appimagetool
    cat << EOF > "${APP_DIR}/ORCA.desktop"
[Desktop Entry]
Name=ORCA
Exec=${BIN_NAME}
Icon=ORCA
Type=Application
Categories=Utility;
EOF

    ECHO "Copy Icon"
    cp ${ICON_SOURCE} ${APP_DIR}
    chmod a+r "${APP_DIR}/ORCA.png"
    ECHO "Build the final AppImage (extract-and-run avoids FUSE issues inside containers)"
    RUN_APPIMAGETOOL
    ECHO "Finalize Binary...."
    if [[ -d "${UPLOADDIR}" ]]; then
        COPY_FILE "${OUTPUT_APPIMAGE}" "${UPLOADDIR}/${varAPPNAME4}_${varORCABRANCH}_${varORCAVERSION}_debian_x86_64.AppImage" "Copy AppImage"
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

function PYINSTALLER_ADD_PROJECTPACKAGES()
{
    #further  modules reqired by ORCA
    ECHO_INFO "Installing further dependencies for ORCA"
    PIP_INSTALL  "future"
    PIP_INSTALL  "plyer"
    PIP_INSTALL  "rsa"
    PIP_INSTALL  "pyasn1"
    PIP_INSTALL  "wakeonlan"
    PIP_INSTALL  "ws4py"
    PIP_INSTALL  "httplib2"
    PIP_INSTALL  "pycparser"
    PIP_INSTALL  "mwclient"
    PIP_INSTALL  "netifaces"
    PIP_INSTALL  "pillow"
    PIP_INSTALL  "adb-shell"
    PIP_INSTALL  "certifi"
    PIP_INSTALL  "telnetlib3"
    PIP_INSTALL  "demjson3"
    PIP_INSTALL  "requests_oauthlib"
    PIP_INSTALL  "oauthlib"
    PIP_INSTALL  "websockets"
    PIP_INSTALL  "charset-normalizer"
    PIP_INSTALL  "ifaddr"
    PIP_INSTALL  "ffpyplayer"

    # PIP_INSTALL  "libbz2"
    # PIP_INSTALL  "liblzma"
    # PIP_INSTALL  "urllib3"
    # ,libbz2,liblzma,urllib3,idna,charset-normalizer,certifi



}