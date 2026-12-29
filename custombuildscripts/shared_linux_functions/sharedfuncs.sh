#!/bin/bash

# set -x

red=$'\e[1;31m'
grn=$'\e[1;32m'
yel=$'\e[1;33m'
blu=$'\e[1;34m'
mag=$'\e[1;35m'
cyn=$'\e[1;36m'
ora=$'\e[1;43m'
end=$'\e[0m'
posversion=$'\e[55G'
deluntileol=$'\e[0K'
sameline_old="\r${deluntileol}\r%s\n"
sameline="\r${deluntileol}\r%s"
# grey_italic=$'\e[3;90m'
grey_italic=$'\e[3;97;48;2;152;152;152m'



INITSHARED=1
export SUDO="sudo "
export PKG="apt"

ECHO_SUB()
{
  PAR_TYPE=$1
  PAR_TEXT=$2
  PAR_LF="\n"

  if [ -n "$3" ]; then
    PAR_LF=""
  fi

  PAR_SILENT=$4

VAR_TYPE_TEXTCOLOR=""


  shopt -s nocasematch
  case ${PAR_TYPE} in
    "WARNING" | "WARN")
      VAR_TYPE_COLOR="[${ora} Warn ${end}]"
      VAR_TYPE_NOCOLOR="[ Warn ]"
      ;;
    "ERROR" | "ERR")
      VAR_TYPE_COLOR="[${red}Error ${end}]"
      VAR_TYPE_NOCOLOR="[Error]"
      ;;
    "PROGRESS" | "PRO")
      VAR_TYPE_COLOR="[${blu} Wait ${end}]"
      VAR_TYPE_NOCOLOR="[ Wait ]"
      ;;
    "TITLE" | "TIT")
      VAR_TYPE_COLOR="[${mag} NEXT ${end}]"
      VAR_TYPE_NOCOLOR="[ Next ]"
      VAR_TYPE_TEXTCOLOR="${mag}"
      ;;
    "OK")
      VAR_TYPE_COLOR="[${grn}  OK  ${end}]"
      VAR_TYPE_NOCOLOR="[  OK  ]"
      ;;
    *)
      VAR_TYPE_COLOR="[${yel} Info ${end}]"
      VAR_TYPE_NOCOLOR="[ Info ]"
      ;;
  esac
  shopt -u nocasematch

  if [ -z "${PAR_SILENT}" ]; then
    printf  "${sameline}%s${PAR_LF}" "${ECHO_SUFFIX}${VAR_TYPE_COLOR} ${VAR_TYPE_TEXTCOLOR}${PAR_TEXT}${end}"
  fi

  if ! [ -z "${LOGFILE}" ]; then
    printf "${ECHO_SUFFIX}${VAR_TYPE_NOCOLOR} %s \n" "${PAR_TEXT}" >> "${LOGFILE}"
  fi
}

ECHO()
{
  PAR_TEXT=$1
  ECHO_SUB "INFO" "${PAR_TEXT}" "$2" "$3"
}

ECHO_INFO()
{
  PAR_TEXT=$1
  ECHO_SUB "INFO" "${PAR_TEXT}" "$2" "$3"
}

ECHO_WARNING()
{
  PAR_TEXT=$1
  ECHO_SUB "WARN" "${PAR_TEXT}" "$2" "$3"
}

ECHO_ERROR()
{
  PAR_TEXT=$1
  ECHO_SUB "ERROR" "${PAR_TEXT}" "$2" "$3"
}

ECHO_SILENT()
{
  PAR_TEXT=$1
  ECHO_SUB "INFO" "${PAR_TEXT}" "$2" "SILENT"
}

ECHO_OK()
{
  PAR_TEXT=$1
  ECHO_SUB "OK" "${PAR_TEXT}" "$2" "$3"
}

ECHO_PROGRESS()
{
  PAR_TEXT=$1
  ECHO_SUB "PROGRESS" "${PAR_TEXT}" "$2" "$3"
}

ECHO_TITLE()
{
  PAR_TEXT=$1
  ECHO_SUB "TITLE" "${PAR_TEXT}" "$2" "$3"
}

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/findfolder.sh"

SET_RELATIVE_PATHES()
{
    #   PAR_BUILDDIR = Path where the compilation should be done
    #   PAR_PROJECTNAME = The Name of the Project (eg.: ORCA or Showcase + _ + OS ) (ORCA_ANDROID)
    #   PAR_SOURCES = The Name of the Target (eg.: ORCA))

    PAR_BUILDDIR=$1
    PAR_PROJECTNAME=$2
    PAR_SOURCES=$3

    export BUILDROOTDIR="${HOME}/${PAR_PROJECTNAME}_${PAR_BUILDDIR}"
    export SOURCEDIR="${HOME}/${PAR_SOURCES}_COPY_OF_SOURCES"
    export TARGETDIR="${HOME}/${PAR_PROJECTNAME}_PREPARED_BUILDSOURCES"
    export BUILDDIR="${BUILDROOTDIR}/builddest"
    CREATE_FOLDER "${BUILDROOTDIR}"
    CREATE_FOLDER "${SOURCEDIR}"
    CREATE_FOLDER "${TARGETDIR}"
    CREATE_FOLDER "${BUILDDIR}"
    export PYTHON_VENVDIR="${BUILDROOTDIR}/python_venv"
}

PKG_GETVERSION()
{
  PAR_PACKAGENAME=$1
  if [ "${PKG}"=="apk" ]; then
    export PKG_VERSION=$(${PKG} show -o "Apt::Cmd::Disable-Script-Warning=true" ${PAR_PACKAGENAME} | grep 'Version')
  fi
  #todo
  if [ "${PKG}"=="pkg" ]; then
    export PKG_VERSION=$(${PKG} show -o "Apt::Cmd::Disable-Script-Warning=true" ${PAR_PACKAGENAME} | grep 'Version')
  fi

}

PKG_INSTALL_SUB()
{
  PAR_PACKAGENAME=$1
  PAR_VERSION=$2
  if [ "${PKG}"=="apk" ]; then
    return ${SUDO}${PKG} install -y ${PAR_PACKAGENAME}${PAR_VBERSION} >> "$LOGFILE" 2>>"${LOGFILE}"
  fi
  if [ "${PKG}"=="pkt" ]; then
    return ${SUDO}${PKG} install -y ${PAR_PACKAGENAME}${PAR_VBERSION} >> "$LOGFILE" 2>>"${LOGFILE}"
	return ${SUDO}${PKG} install -y ${PAR_PACKAGENAME}${PAR_VBERSION} 
  fi

  ECHO_ERROR "No Package Manager found"
  exit 1
}

# Returns 0 if the package is installed
PKG_IS_INSTALLED()
{
  local name=$1

  if command -v dpkg-query &> /dev/null; then
    dpkg-query -W -f='${Status}' "${name}" 2>/dev/null | grep -q "ok installed"
  elif command -v rpm &> /dev/null; then
    rpm -q "${name}" &> /dev/null
  elif command -v pacman &> /dev/null; then
    pacman -Q "${name}" &> /dev/null
  elif command -v apk &> /dev/null; then
    apk info -e "${name}" &> /dev/null
  else
    # Fallback: assume the command is named like the package
    VERIFY_INSTALLED "${name}"
  fi
}

PKG_INSTALL()
{
  # set -x
  local PAR_PACKAGENAME=$1
  local PAR_VERSION=$2
  local CMDEXEC=""
  
  ECHO_PROGRESS "Installing (${PKG}) ${PAR_PACKAGENAME} ....." "NOLF" ${PAR_SILENT}
  local CMDEXEC="${SUDO}${PKG} install -y ${PAR_PACKAGENAME}${PAR_VERSION}"
  echo "Execute: ${CMDEXEC}" >> "$LOGFILE"
  ${CMDEXEC} >> "$LOGFILE" 2>>"${LOGFILE}"
  
  
  if [ $? -eq 0 ]; then
    PKG_GETVERSION ${PAR_PACKAGENAME}
    ECHO_OK "Installed (${PKG}) ${PAR_PACKAGENAME} ${posversion}${PKG_VERSION}" "" ${PAR_SILENT}
  else
    ECHO_ERROR "Install (${PKG}) ${PAR_PACKAGENAME}"
    exit 1
   fi
}

APT_REMOVE()
{
  PAR_PACKAGENAME=$1
  PAR_VERSION=$2
  PAR_SILENT=""
  if [ -n "$3" ]; then
    PAR_SILENT="1"
  fi

  ECHO_PROGRESS "Removing (${PKG}) ${PAR_PACKAGENAME} ....." "NOLF" ${PAR_SILENT}
  ${SUDO}${PKG} remove -y ${PAR_PACKAGENAME}${PAR_VBERSION} >> "${LOGFILE}" 2>>"${LOGFILE}"
  if [ $? -eq 0 ]; then
    ECHO_OK "Removed (${PKG}) " "" ${PAR_SILENT}
    printf  "${sameline}" "[${grn}  OK  ${end}] Removed (${PKG}) ${PAR_PACKAGENAME}" ${PAR_SILENT}
  else
    ECHO_ERROR "Remove (${PKG}) ${PAR_PACKAGENAME} ${posversion}${PKG_VERSION}" "" ${PAR_SILENT}
  fi
}

PIP_INSTALL()
{

  PAR_PACKAGENAME=$1
  PAR_VERSION=$2
  PAR_SILENT=""
  if [ -n "$3" ]; then
    PAR_SILENT="1"
  fi
  PAR_PIPPAR=$4


  ECHO_PROGRESS "Installing (pip3) ${PAR_PIPPAR} ${PAR_PACKAGENAME} ....." "NOLF" ${PAR_SILENT}
  pip3 install ${PAR_PIPPAR} ${PAR_PACKAGENAME}${PAR_VERSION}  >> "${LOGFILE}" 2>>"${LOGFILE}"
  if [ $? -eq 0 ]; then
    VERSION=$(pip3 show ${PAR_PACKAGENAME} | grep 'Version')
    ECHO_OK "Installed (pip3) ${PAR_PACKAGENAME}${PAR_VERSION} ${posversion}$VERSION" "" ${PAR_SILENT}
  else
    ECHO_ERROR "Install (pip3) ${PAR_PACKAGENAME}"
    exit 1
  fi
}

CHECK_FIRSTRUN()
{

ECHO "Firstrun: Looking if $1 exist"
if [ -d "$1" ]; then
    ECHO "Reusing existing build"
    export "FROMSCRATCH=0"
else
    ECHO "Building from scratch"
    export "FROMSCRATCH=1"
fi
}


PYTHON311_Install()
{
  # IF we want to update to python 3.11

  printf  "%s" "[${yel} Info ${end}] Installing (apt) Python3.11 ....."
  printf  "%s" "[ Info ] Installing (apt) Python3.11 ......" >> "${LOGFILE}"
  ${PKG} "software-properties-common" "" 1
  printf  "%s" "[ Info ] add-apt-repository -y ppa:deadsnakes/ppa......" >> "${LOGFILE}"
  sudo add-apt-repository -y ppa:deadsnakes/ppa >> "$LOGFILE"
  if [ $? -ne 0 ]; then
    printf  "\r%s\n" "[${red}Failed${end}] add-apt-repository             $1"
    printf  " %s\n" "[ Failed ]" >> "$LOGFILE"
    exit 1
  fi
  ${PKG} "python3.11" "" 1
  printf  "%s" "[ Info ] update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11......" >> "$LOGFILE"
  sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 3 >> "${LOGFILE}"
  $PKG} "python3.11-distutils" "" 1
  # todo:check python version
  printf  "${sameline}" "[${grn}  OK  ${end}] Installed (apt) Python3.11          "
  printf  " %s\n" "[ OK ] Python3.11" >> "$LOGFILE"
}

# old function to install from zip
BUILDOZER_INSTALL()
{

  printf  "%s" "[${yel} Info ${end}] Installing Buildozer (unzip).....        "
  printf  "%s" "[ Info ] Installing Buildozer (unzip)......" >> "$LOGFILE"

  ECHO_SILENT "unzip $SNAPSHOTDIR/buildozer.zip"
  7z x "$SNAPSHOTDIR/buildozer.zip" >> "$LOGFILE"
  mv "${HOME}/buildozer-master" "${BUILDROOTDIR}/buildozer" >> "$LOGFILE"
  cd "${BUILDROOTDIR}/buildozer" || exit

  printf  "\r%s" "[${yel} Info ${end}] Installing Buildozer (build).....        "
  printf  "%s" "[ Info ] Installing Buildozer (build)......" >> "$LOGFILE"
  python3 setup.py build >> "$LOGFILE" 2>>"$LOGFILE"

  printf  "\r%s" "[${yel} Info ${end}] Installing Buildozer (install).....       "
  printf  "%s" "[ Info ] Installing Buildozer (install)......" >> "$LOGFILE"
  sudo pip3 install  --break-system-packages -e . >> "$LOGFILE" 2>>"$LOGFILE"
  export PATH="${HOME}/.local/bin:$PATH"
  cd "${HOME}" || exit
  printf  "${sameline}" "[${grn}  OK  ${end}] Installed buildozer                        "
  printf  " %s\n" "[ OK ] buildozer" >> "$LOGFILE"
}

CREATE_FOLDER()
{
  PAR_FOLDERNAME=$1
  PAR_SILENT=0
  if [ -n "$2" ]; then
    PAR_SILENT=1
  fi

  ECHO_PROGRESS "Create Folder ${PAR_FOLDERNAME} ....." "NOLF" ${PAR_SILENT}

  if ! [ -d "${PAR_FOLDERNAME}" ]; then
    mkdir "${PAR_FOLDERNAME}" >> "${LOGFILE}"
  fi

  if [ -d "${PAR_FOLDERNAME}" ]; then
    ECHO_OK "Created Folder ${PAR_FOLDERNAME}" "" ${PAR_SILENT}
  else
    ECHO_ERROR "Create Folder ${PAR_FOLDERNAME}"
    exit 1
  fi
}

REMOVE_FOLDER()
{

  PAR_FOLDERNAME=$1
  PAR_SILENT=0
  if [ -n "$2" ]; then
    PAR_SILENT=1
  fi

  ECHO "Remove Folder ${PAR_FOLDERNAME} ....." "NOLF" ${PAR_SILENT}
  if  [ -d "${PAR_FOLDERNAME}" ]; then
    rm -r ${PAR_FOLDERNAME}/* >> "${LOGFILE}" 2>> "${LOGFILE}"
    rm -r ${PAR_FOLDERNAME} >> "${LOGFILE}" 2>> "${LOGFILE}"
  fi

  if ! [ -d "${PAR_FOLDERNAME}" ]; then
    ECHO_OK "Removed Folder ${PAR_FOLDERNAME}" "" ${PAR_SILENT}
  else
    ECHO_ERROR "Remove Folder ${PAR_FOLDERNAME}"
    exit 1
  fi
}

COPY_FILE()
{

  PAR_SOURCEFILE=$1
  PAR_DESTFILE=$2
  PAR_MSGTEXT=$3
  if [ -n "$4" ]; then
    PAR_SILENT=1
  fi


  if [ -n "${PAR_MSGTEXT}" ]; then
    ECHO "${PAR_MSGTEXT}"
  fi

  ECHO_PROGRESS "Copy File ${PAR_SOURCEFILE} to ${PAR_DESTFILE}....." "NOLF" ${PAR_SILENT}

  if ! [[ -f "${PAR_SOURCEFILE}" ]]; then
    ECHO_ERROR "${red}No Source File ${PAR_SOURCEFILE}${end}"
    return 1
  fi
  cp "${PAR_SOURCEFILE}" "${PAR_DESTFILE}" 1>>"$LOGFILE" 2>>"$LOGFILE"

  if ! [[ -f "${PAR_DESTFILE}" ]]; then
    ECHO_ERROR "${red}No Destination File ${PAR_DESTFILE}${end}"
    return 1
  fi
  ECHO_OK "File ${PAR_SOURCEFILE} copied to ${PAR_DESTFILE}" "" ${PAR_SILENT}
}

DELETE_FILE()
{

  PAR_SOURCEFILE=$1
  PAR_MSGTEXT=$2

  if [ -n "${PAR_MSGTEXT}" ]; then
    ECHO "${PAR_MSGTEXT}"
  fi

  if  [[ -f "${PAR_SOURCEFILE}" ]]; then
    rm -f "${PAR_SOURCEFILE}" >> "${LOGFILE}"
  fi
}

COPY_FOLDER()
{

  PAR_SOURCEFOLDER=$1
  PAR_DESTFOLDER=$2
  PAR_COPYFLAGS=$3
  PAR_MSGTEXT=$4

  if [ -n "$5" ]; then
    PAR_SILENT=1
  fi

  if [ -n "${PAR_MSGTEXT}" ]; then
    ECHO "${PAR_MSGTEXT}"
  fi

  ECHO_PROGRESS "Copy Folder ${PAR_SOURCEFOLDER} to ${PAR_DESTFOLDER}....." "NOLF" ${PAR_SILENT}
  if ! [[ -d "${PAR_SOURCEFOLDER}" ]]; then
    ECHO_ERROR "${red}No Source Folder ${PAR_SOURCEFOLDER}${end}"
    return 1
  fi
  rsync -ravz --no-g ${PAR_COPYFLAGS} ${PAR_SOURCEFOLDER}/. "${PAR_DESTFOLDER}" >> "${LOGFILE}"

  if ! [ $? -eq 0 ]; then
    ECHO_ERROR "Copy Folder ${PAR_SOURCEFOLDER} to ${PAR_DESTFOLDER}....."
    exit 1
  fi

  if ! [[ -d "${PAR_DESTFOLDER}" ]]; then
    ECHO_ERROR "${red}No Destination Folder ${PAR_DESTFOLDER}${end}"
    return 1
  fi
  ECHO_OK "Folder ${PAR_SOURCEFILE} copied to ${PAR_DESTFOLDER}" "" ${PAR_SILENT}
}


PYTHON_ACTIVATE_VENV()
{
  PAR_PYTHON_VENVDIR=$1

  if ! [ -z "${PAR_PYTHON_VENVDIR}" ]; then
    LOC_PYTHON_VENVDIR=${PAR_PYTHON_VENVDIR}
  else
    LOC_PYTHON_VENVDIR=${PYTHON_VENVDIR}
  fi

  ECHO_PROGRESS "Activate Python venv (${LOC_PYTHON_VENVDIR})" "NOLF"
  source ${LOC_PYTHON_VENVDIR}/bin/activate
  if [ $? -eq 0 ]; then
    ECHO_OK "Activate Python venv (${LOC_PYTHON_VENVDIR})"
  else
    ECHO_ERROR "Activate Python venv (${LOC_PYTHON_VENVDIR})"
    exit 1
  fi
}

PYTHON_DEACTIVATE_VENV()
{
  ECHO "Deactivate Python venv" "NOLF"
  deactivate
  if [ $? -eq 0 ]; then
    ECHO_OK "Deactivate Python venv"
  else
    ECHO_ERROR "Deactivate Python venv"
  fi
}

PYTHON_INSTALL_VENV()
{
  PAR_PYTHON_VENVDIR=$1

  if ! [ -z "${PAR_PYTHON_VENVDIR}" ]; then
    LOC_PYTHON_VENVDIR=${PAR_PYTHON_VENVDIR}
  else
    LOC_PYTHON_VENVDIR=${PYTHON_VENVDIR}
  fi

  if [ ! -d "${LOC_PYTHON_VENVDIR}" ]
  then
    # PKG_INSTALL "python3-venv"
    ECHO_PROGRESS "Create Python venv ("${LOC_PYTHON_VENVDIR}")....." "NOLF"
    python3 -m venv "${LOC_PYTHON_VENVDIR}"
    if [ $? -eq 0 ]; then
      ECHO_OK "Created Python venv ("${LOC_PYTHON_VENVDIR}")"
    else
      ECHO_ERROR "Create Python venv ("${LOC_PYTHON_VENVDIR}")"
      exit 1
    fi
  else
      ECHO_OK "Reusing Python venv ("${LOC_PYTHON_VENVDIR}")....."
  fi
}

INIT_LOGFILE()
{
  local PAR_MSGTEXT=$1
  local PAR_DONOTDELETEOLD
  
  if ! [ -z "${PAR_DONOTDELETEOLD}" ]; then
    rm -f ${LOGFILE}
  fi
  ECHO "${PAR_MSGTEXT}, Logging to ${LOGFILE}"
  cd "${HOME}" || exit
}

READ_SECRETS()
{
  if [ -f "${SECRETSDIR}/secrets.sh" ]
  then
    ECHO_PROGRESS "Reading Secrets" "NOLF"
    source "${SECRETSDIR}/secrets.sh"
    if [ $? -eq 0 ]; then
      ECHO_OK "Reading Secrets from ${SECRETSDIR}/secrets.sh)"
    else
      ECHO_ERROR "Reading Secrets from ${SECRETSDIR}/secrets.sh)"
      exit 1
    fi
    # Path to Keystore (we create it, if it does not exist)
    export P4A_RELEASE_KEYSTORE="${SECRETSDIR}/release-key.keystore"
  fi
}

INSTALL_KEYSTORE()
{
  # export PATH=$PATH:~/.local/bin/
  if [ -f ${P4A_RELEASE_KEYSTORE} ]
  then
    ECHO_OK "Reusing existing Key/Keystore"
  else
    # A new release key must never be created silently: installations signed with the old key could not be updated anymore.
    # Debug builds do not need it. To create one deliberately, run manually:
    # keytool -genkey -v -keystore "${P4A_RELEASE_KEYSTORE}" -alias "${P4A_RELEASE_KEYALIAS}" -keyalg RSA -keysize 2048 -validity 10000 -storepass "${P4A_RELEASE_KEYSTORE_PASSWD}" -keypass "${P4A_RELEASE_KEYALIAS_PASSWD}" -dname "CN=${ANDROID_KEYSTORE_NAME}, OU=${ANDROID_KEYSTORE_ORGANISATION_UNIT}, O=${ANDROID_KEYSTORE_ORGANISATION}, L=${ANDROID_KEYSTORE_CITY}, ST=${ANDROID_KEYSTORE_REGION}, C=${ANDROID_KEYSTORE_COUNTRYCODE}" >> "${LOGFILE}" 2>>"${LOGFILE}"
    ECHO_ERROR "Release keystore not found: ${P4A_RELEASE_KEYSTORE} (no new key created, release builds will fail)"
  fi

  # Debug builds are signed by gradle with ~/.android/debug.keystore, not with the release key.
  # A fresh WSL / container creates a new one, the signature changes and Android refuses the update.
  # So we keep one debug keystore in the secrets folder (saved by SAVE_DEBUG_KEYSTORE after the first build)
  if [ -f "${SECRETSDIR}/debug.keystore" ]; then
    mkdir -p "${HOME}/.android"
    COPY_FILE "${SECRETSDIR}/debug.keystore" "${HOME}/.android/debug.keystore" "Use debug keystore from secrets"
  else
    ECHO "No debug keystore in secrets, it will be saved after the build"
  fi
}

SAVE_DEBUG_KEYSTORE()
{
  # Saves the debug keystore created by gradle into the secrets folder, if not already there (see INSTALL_KEYSTORE)
  if [ ! -f "${SECRETSDIR}/debug.keystore" ] && [ -f "${HOME}/.android/debug.keystore" ]; then
    COPY_FILE "${HOME}/.android/debug.keystore" "${SECRETSDIR}/debug.keystore" "Save debug keystore to secrets"
  fi
}

UPDATE_SYSTEM()
{
  cd "${HOME}" || exit
  ECHO_PROGRESS "Update repositories ....." "NOLF"
  ${SUDO}${PKG} update -qq >> "${LOGFILE}" 2>>"${LOGFILE}"
  if [ $? -eq 0 ]; then
    ECHO_OK "Update repositories"
  else
    ECHO_ERROR "Update repositories"
  fi
}


UPGRADE_SYSTEM()
{
  cd "${HOME}" || exit
  ECHO_PROGRESS "Upgrade repositories ....." "NOLF"
  # ${SUDO}${PKG} -y upgrade >> "${LOGFILE}" 2>>"${LOGFILE}"
  ${SUDO}${PKG} -y upgrade
  if [ $? -eq 0 ]; then
    ECHO_OK "Upgrade repositories"
  else
    ECHO_ERROR "Upgrade repositories"
  fi

}

DELETEOLDBUILDS()
{
    # $1 = Folder to search
    # $2 = Files (with Wildcard) to delete)

    PAR_FOLDER=$1
    PAR_FILES=$2
    ECHO_OK "Remove any old Build from ${PAR_FOLDER} (${PAR_FILES})"
    cd "${PAR_FOLDER}" || exit
    for f in ${PAR_FILES}
    do
      find . -name "${f}" -type f -delete >> "$LOGFILE"
    done
    cd "$HOME" || exit
}

LINUX_FINDNEWBUILDS()
{
  # Only search in the PyInstaller dist folder, the build folder contains an intermediate ORCA.bin as well
  export BUILD_BIN=$(find "${BUILDDIR}/" -type f -name "ORCA.bin" -path "*/dist/*" -print -quit)


  if [ -n "${BUILD_BIN}" ]; then
    ECHO_INFO "Found BIN: '${BUILD_BIN}'"
  else
    ECHO_WARNING "No BIN found!"
  fi
}


ANDROID_FINDNEWBUILDS()
{
  # ECHO "Searching for APK"
  export BUILD_APK=$(find "${BUILDDIR}/bin/" -type f -name "*.apk")

  if [ -n "${BUILD_APK}" ]; then
    ECHO_INFO "Found APK: '${BUILD_APK}'"
  else
    ECHO_WARNING "No APK found!"
  fi

  export BUILD_AAB=$(find "${BUILDDIR}/bin/" -type f -name "*.aab")
  if [ -n "${BUILD_AAB}" ]; then
    ECHO_INFO "Found AAB: '${BUILD_AAB}'"
  else
    ECHO_INFO "No AAB created (debug build)"
  fi

}

STARTTIMER()
{
  StartTime=$( date +%s.%N )
  export StartTime
}

ENDTIMER()
{
  elapsed_time=$( date +%s.%N --date="$StartTime seconds ago" )
  local duration=${elapsed_time/.*}
  local shiff=$duration
  local secs=$((shiff % 60));  shiff=$((shiff / 60));
  local mins=$((shiff % 60));  shiff=$((shiff / 60));
  local hours=$shiff
  local splur; if [ $secs  -eq 1 ]; then splur=''; else splur='s'; fi
  local mplur; if [ $mins  -eq 1 ]; then mplur=''; else mplur='s'; fi
  local hplur; if [ $hours -eq 1 ]; then hplur=''; else hplur='s'; fi
  if [[ $hours -gt 0 ]]; then
      txt="$hours hour$hplur, $mins minute$mplur, $secs second$splur"
  elif [[ $mins -gt 0 ]]; then
      txt="$mins minute$mplur, $secs second$splur"
  else
      txt="$secs second$splur"
  fi
  ECHO "Compile Time $txt (from $duration seconds)"
}

INIT_SYSTEM()
{
  PKG_SUFFIX=""
  sudo --help >/dev/null 2>/dev/null
  if ! [ $? -eq 0 ]; then
      ECHO "No sudo on this system"
      SUDO=""
  fi
  ${SUDO}pkg list-installed >/dev/null 2>/dev/null
  if [ $? -eq 0 ]; then
      PKG="pkg"
      ECHO "using pkg as package manager"
      return
  else
    ${SUDO}apt --help >/dev/null 2>/dev/null
    if [ $? -eq 0 ]; then
      PKG="apt"
      ECHO "using apt as package manager"
      return
    fi
  fi

  ECHO_ERROR "No package manager found, aborting.."
  exit 1
}

VERIFY_INSTALLED()
{
  PKGNAME=$1
  
  if command -v ${PKGNAME} &> /dev/null; then
    return 0
  else
    return 1
  fi

  
  
  #which ${PKGNAME} > /dev/null 2>/dev/null
  #if [ $? -eq 0 ]; then
  #  return 0
  #else
  #  return 1
  #fi
}

DOWNLOAD_GIT()
{
 echo "..."
}

RUN_BUILDOZER()
{
  ECHO_PROGRESS "Run buildozer" "NOLF"
  cd ${BUILDDIR} || exit

  local RC

  if [ "${FROMSCRATCH}" == "1" ]; then
    # a full build takes long, so show the output on the screen as well
    P4A_NUM_WORKERS=8 buildozer -v android debug 2>&1 | tee -a "${LOGFILE}"
    RC=${PIPESTATUS[0]}
  else
    # recompile: output only into the logfile
    P4A_NUM_WORKERS=8 buildozer -v android debug >> "${LOGFILE}" 2>&1
    RC=$?
  fi
  if [ ${RC} -ne 0 ]; then
    ECHO_ERROR "Buildozer Failed"
    tail -n 80 "${LOGFILE}"
    exit 1
  fi
  ECHO_OK "Run buildozer"
}

RUN_PYINSTALLER()
{
  ECHO_PROGRESS "Run pyinstaller" "NOLF"
  cd "${BUILDDIR}" || exit 1

  # PyInstaller imports kivy for the analysis: by default kivy takes over the python logging and opens it
  # down to TRACE, which writes some 100000 lines into the log. KIVY_LOG_MODE=PYTHON keeps the python logging untouched.
  export KIVY_LOG_MODE=PYTHON
  export KIVY_NO_FILELOG=1

  local RC

  if [ "${FROMSCRATCH}" == "1" ]; then
    python3 -B -m PyInstaller --noconfirm --clean debian.spec 2>&1 | tee -a "${LOGFILE}"
    RC=${PIPESTATUS[0]}
  else
    python3 -B -m PyInstaller --noconfirm --clean debian.spec >> "${LOGFILE}" 2>&1
    RC=$?
  fi

  if [ ${RC} -ne 0 ]; then
    ECHO_ERROR "pyinstaller Failed"
    tail -n 80 "${LOGFILE}"
    exit 1
  fi
  ECHO_OK "Run pyinstaller"
}

### dummy functions here

PREPARE_SOURCES()
{
    ECHO_ERROR "You should never see this, likely you haven't defined a PREPARE_SOURCES in the buildfuncs_'PROJECTNAME'.sh script"
    exit 1
}

COPY_SOURCES()
{
    ECHO_ERROR "You should never see this, likely you haven't defined a COPY_SOURCES in the buildfuncs_'PROJECTNAME'.sh script"
    exit 1
}


IS_PROZESS_RUNNING()
{

    # Zählt alle passenden Prozesse, schließt aber die eigene Funktion/Shell aus
    local count
    count=$(ps aux | grep -i "$1" | grep -v "grep" | grep -v "$$" | wc -l)

    if [ "$count" -gt 0 ]; then
        # echo "Prozess '$1' läuft ($count Instanz/en gefunden)."
        return 0
    else
        # echo "Prozess '$1' läuft nicht."
        return 1
    fi
}

IS_PROZESS_RUNNING_ORG()
{
    
    SERVICE=$1
    RESULT=$(ps -ef | grep -c $SERVICE | grep -v "grep" | grep -v $0)
    if [ $RESULT -gt 1 ]; then
        # ECHO_INFO "$SERVICE Running: $RESULT"
        return 0
    else
        # ECHO_INFO "$SERVICE Not Running: $RESULT"
        return 1
    fi

    exit 1
}

SCRIPT="${BASH_SOURCE[0]}"
ECHO "${grey_italic}Loading $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')${end}"
