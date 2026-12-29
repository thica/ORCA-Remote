# -*- mode: python ; coding: utf-8 -*-

from os import listdir
from os.path import isdir
from os.path import join
import os

from kivy_deps import sdl2, glew   # gstreamer is intentionally not bundled (ffpyplayer is used)

EXCLUDE_SUFFIXES = ('.pdb', '.duplicate1')

uBUILDDIR = os.getenv("BUILDDIR")
uBUILDSOURCES = os.getenv("TARGETDIR")
uORGSOURCES = os.getenv("SOURCEDIR")

# print only the variables used here: the environment contains credentials (e.g. tokens), which must not get into the log
for key in ("BUILDDIR", "TARGETDIR", "SOURCEDIR"):
    print(f"Key:{key} = {os.getenv(key)}")

def FilterToc(aToc):
    """Remove debug symbols and duplicate artifacts from a TOC list"""
    return [t for t in aToc if not t[0].lower().endswith(EXCLUDE_SUFFIXES)]

def GetFileList(uRootDir:str):
    aDirList = []
    uItem:str
    try:
        for uItem in listdir(uRootDir):
            if not isdir(join(uRootDir, uItem)):
                if uItem.endswith(".py"):
                    aDirList.append(uRootDir + '\\' + uItem)
            else:
               aDirList.extend(GetFileList(uRootDir+"\\"+uItem))
    except Exception as e:
        print(u'can\'t get File list:' + str(e) + " :" + uRootDir)
    return aDirList


def GetInterFaces():
    uRootDir = uORGSOURCES+'\\src\\interfaces'
    return GetFileList(uRootDir)

def GetScripts():
    uRootDir = uORGSOURCES+'\\src\\scripts'
    return GetFileList(uRootDir)

def GetPlatforms():
    oDirList = []
    uRootDir = uORGSOURCES+'\\src\\ORCA\\utils\\platform\\generic'
    oDirList  = GetFileList(uRootDir)
    uRootDir = uORGSOURCES+'\\src\\ORCA\\utils\\platform\\win'
    oDirList.extend(GetFileList(uRootDir))
    return oDirList


block_cipher = None

aSources=[uBUILDSOURCES+'\\main.py'] + GetInterFaces()  + GetScripts() + GetPlatforms()

# pathex=['c:\\BUILDTMP\\builddest'],

a = Analysis( aSources,
              pathex=[uBUILDDIR],
              binaries=[],
              datas=[],
              hiddenimports=[],
              hookspath=[],
              runtime_hooks=[],
              excludes=[],
              win_no_prefer_redirects=False,
              win_private_assemblies=False,
              cipher=block_cipher,
              noarchive=False)

# Remove debug symbols and duplicates (must run after Analysis)
a.binaries = FilterToc(a.binaries)
a.datas = FilterToc(a.datas)

pyz = PYZ(a.pure, a.zipped_data,cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          [],
          exclude_binaries=True,
          name=os.path.join('build\\pyi.win32\\ORCA','ORCA.exe'),
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=False,
          contents_directory="",
          console=False )

coll = COLLECT(exe,
               FilterToc(Tree(uBUILDSOURCES)),
               a.binaries,
               a.zipfiles,
               a.datas,
               *[FilterToc(Tree(p)) for p in (sdl2.dep_bins + glew.dep_bins)],
               strip=False,
               upx=False,
               name=os.path.join('dist', 'ORCA'))