# -*- mode: python ; coding: utf-8 -*-

from os import listdir
from os.path import isdir
from os.path import join
import os

from kivy.tools.packaging.pyinstaller_hooks import get_deps_minimal, get_deps_all, hookspath, runtime_hooks
# from kivy_deps import sdl2, glew, gstreamer

uBUILDDIR = os.getenv("BUILDDIR")
uBUILDSOURCES = os.getenv("APP_SOURCE_DIR")
uORGSOURCES = os.getenv("SOURCEDIR")

def GetFileList(uRootDir:str):
    aDirList = []
    uItem:str
    try:
        for uItem in listdir(uRootDir):
            if not isdir(join(uRootDir, uItem)):
                if uItem.endswith(".py"):
                    aDirList.append(uRootDir + '/' + uItem)
            else:
               aDirList.extend(GetFileList(uRootDir+"/"+uItem))
    except Exception as e:
        print(u'can\'t get File list:' + str(e) + " :" + uRootDir)
    return aDirList


def filter_binaries(all_binaries):
    '''Exclude binaries provided by system packages, and rely on .deb dependencies
    to ensure these binaries are available on the target machine.


    We need to remove OpenGL-related libraries so we can distribute the executable
    to other linux machines that might have different graphics hardware. If you
    bundle system libraries, your application might crash when run on a different
    machine with the following error during kivy startup:


    Fatal Python Error: (pygame parachute) Segmentation Fault


    If we strip all libraries, then PIL might not be able to find the correct _imaging
    module, even if the `python-image` package has been installed on the system. The
    easy way to fix this is to not filter binaries from the python-imaging package.


    We will strip out all binaries, except libpython2.7, which is required for the
    pyinstaller-frozen executable to work, and any of the python-* packages.
    '''


    print('Excluding system libraries')
    import subprocess
    excluded_pkgs  = set()
    excluded_files = set()
    whitelist_prefixes = ('libpython3.', 'python-', 'python3-')
    binaries = []


    for b in all_binaries:
        try:
            output = subprocess.check_output(['dpkg', '-S', b[1]], stderr=open('/dev/null'))
            p, path = output.split(':', 2)
            if not p.startswith(whitelist_prefixes):
                excluded_pkgs.add(p)
                excluded_files.add(b[0])
                print(' excluding {f} from package {p}'.format(f=b[0], p=p))
        except Exception:
            pass


    print('Your exe will depend on the following packages:')
    print(excluded_pkgs)


    #inc_libs = set(['libpython3.12.so.1.0'])
    inc_libs = set(['libpython3.14.so.1.0'])
    binaries = [x for x in all_binaries if x[0] not in excluded_files]
    return binaries


def GetInterFaces():
    uRootDir = uORGSOURCES+'/src/interfaces'
    return GetFileList(uRootDir)

def GetScripts():
    uRootDir = uORGSOURCES+'/src/scripts'
    return GetFileList(uRootDir)

def GetPlatforms():
    oDirList = []
    uRootDir = uORGSOURCES+'/src/ORCA/utils/platform/generic'
    oDirList  = GetFileList(uRootDir)
    uRootDir = uORGSOURCES+'/src/ORCA/utils/platform/linux'
    oDirList.extend(GetFileList(uRootDir))
    return oDirList

block_cipher = None

aSources=[uBUILDSOURCES+'/main.py'] + GetInterFaces()  + GetScripts() + GetPlatforms()
# aSources=[uBUILDSOURCES+'/main.py']

a = Analysis( aSources,
              pathex=[uBUILDSOURCES],
              binaries=[],
              datas=[],
              hiddenimports=[],
              hookspath=[],
              runtime_hooks=[],
              excludes=[],
              win_no_prefer_redirects=False,
              win_private_assemblies=False,
              cipher=block_cipher,
              noarchive=False
              )

pyz = PYZ(a.pure, a.zipped_data,cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          [],
          exclude_binaries=True,
          name="ORCA.bin",
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          contents_directory="",
          console=True )

# binaries = filter_binaries(a.binaries)

# Exclude System Libries
excluded_libs = ('libstdc++.so', 'libgcc_s.so', 'libX11.so', 'libdrm.so', 'libGL', 'libEGL')
a.binaries = [x for x in a.binaries if not x[0].startswith(excluded_libs)]

coll = COLLECT(exe,
               Tree(uBUILDSOURCES),
               a.binaries,
               a.zipfiles,
               a.datas,
               strip=False,
               upx=True,
               name=os.path.join('dist', 'ORCA'))


# coll = COLLECT(exe,
#                Tree(uBUILDSOURCES),
#                binaries,
#                a.zipfiles,
#                a.datas,
#                *[Tree(p) for p in (sdl2.dep_bins + glew.dep_bins + gstreamer.dep_bins)],
#                strip=False,
#                upx=True,
#                name=os.path.join('dist', 'ORCA_DEBIAN'))
