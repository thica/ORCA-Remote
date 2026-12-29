#!/bin/bash

# set -x

function INSTALL_BUILDOZER_CORE()
{
  export VERSION_AUTOCONF="=2.69-11"

  export VERSION_CYTHON="==0.29.33"
  # export VERSION_CYTHON="==3.2.4"
  export VERSION_SETUPTOOLS="==84.2.1"
  export VERSION_GIT="=1:2.17.1-1ubuntu0.5"
  export VERSION_ZIP="=3.0-11build1"
  export VERSION_UNZIP="=6.0-21ubuntu1"

  export VERSION_LIBTOOL="=2.4.6-2"
  export VERSION_PKG_CONFIG="=0.29.1*"
  export VERSION_ZLIB1G_DEV="=1:1.2.11.dfsg-0ubuntu2"
  export VERSION_LIBNCURSES5_DEV="=6.1-1ubuntu1.18.04"
  export VERSION_LIBTINFO5="=6.1-1ubuntu1.18.04"
  export VERSION_CMAKE="=3.10.2-1ubuntu2.18.04.1"
  export VERSION_LIBFFI_DEV="=3.2.1-8"

  export VERSION_BUILDOZER="==1.6.0"
  export VERSION_WHEEL="==0.48.0"

  #overwrites

  export VERSION_AUTOCONF=""
  export VERSION_GIT=""
  export VERSION_ZIP=""
  export VERSION_UNZIP=""
  export VERSION_LIBTOOL=""
  export VERSION_PKG_CONFIG=""
  export VERSION_ZLIB1G_DEV=""
  export VERSION_LIBNCURSES5_DEV=""
  export VERSION_LIBTINFO5=""
  export VERSION_CMAKE=""
  export VERSION_LIBFFI_DEV=""

  cd "${HOME}" || exit

  # taken from Docker
  ECHO "Installing standard dependencies"
  PKG_INSTALL "autoconf" ${VERSION_AUTOCONF}
  PKG_INSTALL "automake"
  PKG_INSTALL "build-essential"
  PKG_INSTALL "ccache"
  PKG_INSTALL "cmake"
  PKG_INSTALL "gettext"
  PKG_INSTALL "git"
  PKG_INSTALL "libffi-dev"
  PKG_INSTALL "libltdl-dev"
  PKG_INSTALL "libssl-dev"
  PKG_INSTALL "libtool"
  PKG_INSTALL "openjdk-17-jdk"
  # PKG_INSTALL "openjdk-21-jdk"
  PKG_INSTALL "patch"
  PKG_INSTALL "pkg-config"
  PKG_INSTALL "python3-pip"
  PKG_INSTALL "python3-setuptools"
  PKG_INSTALL "python3-venv"
  PKG_INSTALL "unzip"
  PKG_INSTALL "zip"
  PKG_INSTALL "zlib1g-dev"


  # CTH further packages
  ECHO "Installing further dependencies"
  PKG_INSTALL "p7zip-full"
  PKG_INSTALL "libncurses5-dev"
  PKG_INSTALL "libncursesw5-dev"
  PKG_INSTALL "software-properties-common"
  PKG_INSTALL "dirmngr"
  PKG_INSTALL "apt-transport-https"
  PKG_INSTALL "lsb-release"
  PKG_INSTALL "ca-certificates"
  PKG_INSTALL "autopoint"
  PKG_INSTALL "m4"

  # not reqiered for buildozer
  PKG_INSTALL "mc"

  # temp disabled APT_INSTALL "libtinfo5"
  # create virtual environments
  PYTHON_INSTALL_VENV ""
  PYTHON_ACTIVATE_VENV ""

  ECHO "Installing standard python dependencies"

  #/home/kivy/ORCA_ANDROID_BUILDDIR/builddest/.buildozer/android/platform/build-arm64-v8a_armeabi-v7a/build/other_builds/hostpython3/desktop/hostpython3/native-build/python3 -m pip install --upgrade pip

  PIP_INSTALL "pip"             "" "" "--upgrade"
  PIP_INSTALL "cython"          "${VERSION_CYTHON}"
  PIP_INSTALL "setuptools"      "${VERSION_SETUPTOOLS}"
  PIP_INSTALL "wheel"           "${VERSION_WHEEL}"
  PIP_INSTALL "buildozer"       "${VERSION_BUILDOZER}"

  #some bugfixes
  export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
  export PATH=$JAVA_HOME/bin:$PATH

}

function BUILDOZER_SET_PIP_CONSTRAINTS()
{
  # This bypasses some buildozer / p4a errors
  # First Line: no actual wheel available for charset normalizer
  # Second Line: Fixing mixed pip versions created by buildozer / p4a
  # Called on every run, as a reused build does not run INSTALL_BUILDOZER_CORE
  export CTH_CONSTARINTS="${PROJECT_BUILDSCRIPTS}/pip-constraints.txt"
  echo "charset-normalizer==3.4.4" > "${CTH_CONSTARINTS}"
  echo "pip==25.3" >> "${CTH_CONSTARINTS}"
  export PIP_CONSTRAINT="${CTH_CONSTARINTS}"
  ECHO_INFO "Using pip constraints: ${PIP_CONSTRAINT}"
}

function BUILDOZER_PATCH_BUILDTOOLS()
{
  # buildozer 1.6.0 always picks the newest build-tools, previews included (e.g. 38.0.0-rc2).
  # It drops the dash (38.0.0rc2), sdkmanager cannot find that package and the build stops at aidl.
  # Patch: ignore preview versions of the build-tools (buildozer issue #2067 / PR #2068).
  # Called on every run (venv must be active), as a reused build does not run INSTALL_BUILDOZER_CORE.
  # Exit codes of the python part: 0 = patched, 1 = already patched, 2 = code not found
  python - <<'EOF'
import sys
import pathlib
import buildozer.targets.android as oModule
oPath = pathlib.Path(oModule.__file__)
uSource = oPath.read_text()
uOld = "            build_tools_versions.append(parse(version))\n"
uNew = "            if not parse(version).is_prerelease:\n                build_tools_versions.append(parse(version))\n"
if uNew in uSource:
    sys.exit(1)
if uOld in uSource:
    oPath.write_text(uSource.replace(uOld, uNew))
    sys.exit(0)
sys.exit(2)
EOF
  local iRet=$?
  if [ "${iRet}" == "0" ]; then
    ECHO_OK "Buildozer patched: preview build-tools are ignored"
  elif [ "${iRet}" == "1" ]; then
    ECHO_INFO "Buildozer build-tools patch already applied"
  else
    ECHO_WARNING "Buildozer build-tools patch not applied: code not found (buildozer version changed?)"
  fi
}

