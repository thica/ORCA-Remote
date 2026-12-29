# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import os
from typing import List
from pathlib import Path

from kivy.logger            import Logger
from ORCA.utils.platform    import OS_GetUserDownloadsDataPath
from ORCA.utils.Path        import cPath
from ORCA.utils.FileName    import cFileName
from ORCA.vars.Helpers      import GetEnvVar
from ORCA.Globals           import Globals
from ORCA.vars.Helpers      import GetEnvVar

def Linux_GetDataDir() -> cPath:
    """
    tries to find an already installed data folder
    and sets a default, if none has been found
    """

    uRootPath:str       = '/'
    uSubDir:str         = 'OrcaRemote'
    uUserDataDir:str    = str(OS_GetUserDownloadsDataPath())
    bAppImage:bool      = bool(GetEnvVar("APPIMAGE"))
    Logger.debug('Linux Root Folder = '+uRootPath)

    try:
        uUserDataDir = Globals.oApp.user_data_dir
    except Exception:
        pass

    # standard user data location (XDG), default is ~/.local/share
    uXdgDataHome:str = GetEnvVar("XDG_DATA_HOME")
    if not uXdgDataHome:
        uXdgDataHome = os.path.join(str(Path.home()), ".local", "share")
    oLocalShare:cPath = cPath(uXdgDataHome) + uSubDir

    aTestDirs:List[cPath] = [cPath(uUserDataDir) + uSubDir, cPath(OS_GetUserDownloadsDataPath()) + uSubDir, cPath(uRootPath) + uSubDir]

    if bAppImage:
        # The AppImage is mounted read only: the current working dir (the app folder)
        # must never be a candidate for the data dir.
        # Create() creates missing parent folders as well
        oLocalShare.Create()
        aTestDirs.insert(0, oLocalShare)
    else:
        aTestDirs.insert(1, oLocalShare)
        aTestDirs.append(cPath(os.getcwd()))

    # First try to find an existing Orca data dir
    for oTestDir in aTestDirs:
        Logger.debug(f'Try to find Orca installations file at: {oTestDir}')
        if (cFileName(cPath(oTestDir)+'actions') + 'actions.xml').Exists():
            Logger.debug(f'Found Orca installations file at {oTestDir}')
            return oTestDir

    # Then try to find a dir with the fallback files
    for oTestDir in aTestDirs:
        Logger.debug(f'Try to find Orca installations file (Fallback) at: {oTestDir}')
        if (cFileName(cPath(oTestDir)+'actions') + 'actionsfallback.xml').Exists():
            Logger.debug(f'Found Orca installations file (Fallback) at {oTestDir}')
            return oTestDir

    # if we haven't found anything try to find the best writable location
    Logger.error('Haven\'t found Orca installations file')

    for oTestDir in aTestDirs:
        if oTestDir.IsWriteable():
            Logger.debug(f'Fallback: Trying Orca installations file at: {oTestDir}')
            return oTestDir

    # if we are here, we failed
    return cPath(OS_GetUserDownloadsDataPath()) + uSubDir


def Linux_GetDataDirOld() -> cPath:
    """
    tries to find an already installed data folder
    and sets a default, if none has been found
    """

    uRootPath:str       = '/'
    uSubDir:str         = 'OrcaRemote'
    uUserDataDir:str    = str(OS_GetUserDownloadsDataPath())
    Logger.debug('Linux Root Folder = '+uRootPath)

    try:
        uUserDataDir = Globals.oApp.user_data_dir
    except:
        pass

    # First try to Find existing Orca Data Dir

    if GetEnvVar("APPIMAGE"):
        aTestDirs:List[cPath]=[cPath(uUserDataDir)+uSubDir, cPath(OS_GetUserDownloadsDataPath())+uSubDir,cPath(uRootPath)+uSubDir,cPath(os.getcwd())]
        oTmp:cPath=(cPath(str(Path.home())) + ".local")
        oTmp.Create()
        oTmp = oTmp + "share"
        oTmp.Create()
        oTmp = oTmp+uSubDir
        oTmp.Create()
        aTestDirs.insert(0,oTmp)
    else:
        aTestDirs: List[cPath] = [cPath(uUserDataDir) + uSubDir,  ((cPath(os.getcwd()) + ".local") + "share") + uSubDir,   cPath(OS_GetUserDownloadsDataPath()) + uSubDir, cPath(uRootPath) + uSubDir,  cPath(os.getcwd())]

    for oTestDir in aTestDirs:
        Logger.debug(f'Try to find Orca installations file at: {oTestDir}')
        if (cFileName(cPath(oTestDir)+'actions') + 'actions.xml').Exists():
            Logger.debug(f'Found Orca installations file at {oTestDir}')
            return oTestDir


    # First try to Find existing Orca Data Dir
    for oTestDir in aTestDirs:
        Logger.debug(f'Try to find Orca installations file (Fallback) at: {oTestDir}')
        if (cFileName(cPath(oTestDir)+'actions') + 'actionsfallback.xml').Exists():
            Logger.debug(f'Found Orca installations file (Fallback) at {oTestDir}')
            return oTestDir

    # if we haven't found anything try to find the best writable location
    Logger.error('Haven\'t found Orca installations file')

    for oTestDir in aTestDirs:
        if oTestDir.IsWriteable():
            Logger.debug(f'Fallback: Trying Orca installations file at: {oTestDir}')
            return oTestDir

    #if we are here, we failed
    return cPath(OS_GetUserDownloadsDataPath()+uSubDir)

def GetUserDataPath() -> cPath:
    """ Gets the path to the user folder """

    oPathRoot = Linux_GetDataDir()
    return oPathRoot
