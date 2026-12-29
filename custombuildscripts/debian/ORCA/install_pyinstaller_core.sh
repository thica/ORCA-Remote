#!/bin/bash

# set -x

SCRIPT="${BASH_SOURCE[0]}"
ECHO "${grey_italic}Loading $(basename "$SCRIPT"), Version: $(date -r "$SCRIPT" '+%Y-%m-%d %H:%M:%S')${end}"

function INSTALL_PYINSTALLER_CORE()
{
    local VERSION_PYTHON="${VERSION_PYTHON:-3.14}"
    cd "${HOME}" || exit
    ECHO "Installing standard python pyinstaller dependencies"


    # UPDATE_SYSTEM
    # PKG_INSTALL "software-properties-common"
    # ${SUDO}add-apt-repository -y universe
    # UPDATE_SYSTEM

    PKG_INSTALL "p7zip-full"
    PKG_INSTALL "python3-pip"
    PKG_INSTALL "python3-dev"
    PKG_INSTALL "python3-venv"
    PKG_INSTALL "curl"
    PKG_INSTALL "zip"             "$VERSION_ZIP"
    PKG_INSTALL "unzip"           "$VERSION_UNZIP"
    PKG_INSTALL "git"
    PKG_INSTALL "ffmpeg"
    PKG_INSTALL "gstreamer1.0-plugins-base"
    PKG_INSTALL "gstreamer1.0-plugins-good"
    # For some packages no whhel might be available eg.: netifaces
    PKG_INSTALL  "build-essential"
    PKG_INSTALL "mc"

    ECHO "Installing uv and python ${VERSION_PYTHON}"
    if ! command -v uv >/dev/null 2>&1; then
        curl -LsSf https://astral.sh/uv/install.sh | sh >> "$LOGFILE" 2>&1
    fi
    export PATH="${HOME}/.local/bin:${PATH}"
    uv python install "${VERSION_PYTHON}" >> "$LOGFILE" 2>&1
    ECHO "Creating virtual environment"
    uv venv --python "${VERSION_PYTHON}" --seed "${PYTHON_VENVDIR}" >> "$LOGFILE" 2>&1
    PYTHON_ACTIVATE_VENV ""

    ECHO "Installing standard python dependencies"
    PIP_INSTALL "pip"             "" "" "--upgrade"
    PIP_INSTALL "setuptools"      "${VERSION_SETUPTOOLS}"
    PIP_INSTALL "wheel"
    PIP_INSTALL "virtualenv"
    PIP_INSTALL "kivy[base]"
    PIP_INSTALL "kivy_examples"
    PIP_INSTALL "pygments"
    PIP_INSTALL "docutils"
    PIP_INSTALL "PyInstaller"

}
