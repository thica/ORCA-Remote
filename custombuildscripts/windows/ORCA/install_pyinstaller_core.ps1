
function INSTALL_PYINSTALLER_CORE
{
    ECHO_INFO "Install Kivy Dependencies"
    <#
    rem call :PIP_INSTALL --upgrade pip
    python.exe -m pip install --upgrade pip
    rem python -m pip install --upgrade pip
    REM Install/Upgrade Kivy Dependencies wheel Version 0.33.6

    REM Install/Upgrade Kivy Dependencies setuptools Version 40.6.2
    rem call :PIP_INSTALL --upgrade "setuptools==40.6.2"
    call :PIP_INSTALL --upgrade "setuptools"
    rem Install Kivy Dependencies docutils Version 0.15.2
    rem call :PIP_INSTALL "docutils==0.15.2"
    call :PIP_INSTALL "docutils"
    rem Install Kivy Dependencies pygments Version 2.5.2
    rem call :PIP_INSTALL "pygments==2.5.2"
    call :PIP_INSTALL "pygments"
    rem Install Kivy Dependencies pypiwin32 Version 223
    call :PIP_INSTALL "pypiwin32"
    rem call :PIP_INSTALL "pywin32==227"
    call :PIP_INSTALL "pywin32"
    rem Install Kivy Dependencies kivy_deps.sdl2 Version 0.1.22
    rem call :PIP_INSTALL "kivy_deps.sdl2==0.1.22"
    call :PIP_INSTALL "kivy_deps.sdl2"
    rem Install Kivy Dependencies kivy_deps.glew
    call :PIP_INSTALL "docutils"
    rem call :PIP_INSTALL "kivy_deps.glew==0.1.12"
    call :PIP_INSTALL "kivy_deps.glew"
    rem Install GStreamer Version 0.1.17
    rem call :PIP_INSTALL "kivy_deps.gstreamer==0.1.17"
    call :PIP_INSTALL "kivy_deps.gstreamer"
    rem Install Kivy Version 1.11.0
    call :PIP_INSTALL "kivy==2.3.0"
    rem Install OpenCv (for testing)
    pip3 install opencv-python >> %LOGFILE%
    rem Install pyinstaller Version 3.5
    call: PIP_INSTALL "pyinstaller"
    #>

    PYTHON_INSTALL_VENV ""
    PYTHON_ACTIVATE_VENV ""
    ECHO_INFO "Installing standard python dependencies"
    PIP_INSTALL "wheel"
    PIP_INSTALL "setuptools"
    PIP_INSTALL "docutils"
    PIP_INSTALL "pygments"
    PIP_INSTALL "pywin32"
    PIP_INSTALL "kivy" "==2.3.2"
    PIP_INSTALL "kivy_deps.glew"
    PIP_INSTALL "kivy_deps.angle"
    PIP_INSTALL "kivy_deps.gstreamer"
    PIP_INSTALL "pyinstaller"

}