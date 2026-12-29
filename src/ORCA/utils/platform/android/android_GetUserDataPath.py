# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Optional

# noinspection PyUnresolvedReferences
from jnius                   import autoclass
# noinspection PyUnresolvedReferences
from android                 import mActivity
from kivy.logger             import Logger

from ORCA.utils.platform     import OS_CheckPermissions
from ORCA.utils.Path         import cPath
from ORCA.utils.FileName     import cFileName

uSubDir:str = 'OrcaRemote'


def _GetSharedDocumentsBase() -> Optional[cPath]:
    """ The public Documents folder in shared storage (needs 'All files access') """
    try:
        Environment = autoclass('android.os.Environment')
        return cPath(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOCUMENTS).getAbsolutePath())
    except Exception as e:
        Logger.error(f'Android GetDataDir: Can\'t get shared Documents folder: {e}')
        return None


def _GetAppExternalBase() -> Optional[cPath]:
    """ The app specific external folder Android/data/<package>/files (needs no permission, deleted on uninstall) """
    try:
        oDir = mActivity.getExternalFilesDir(None)
        if oDir is not None:
            return cPath(oDir.getAbsolutePath())
    except Exception as e:
        Logger.error(f'Android GetDataDir: Can\'t get app specific external folder: {e}')
    return None


def _GetInternalBase() -> Optional[cPath]:
    """ The internal app folder /data/user/0/<package>/files (last resort, not accessible for users) """
    try:
        return cPath(mActivity.getFilesDir().getAbsolutePath())
    except Exception as e:
        Logger.error(f'Android GetDataDir: Can\'t get internal app folder: {e}')
        return None


def Android_GetDataDir() -> cPath:
    """
    tries to find an already installed data folder
    and sets a default, if none has been found

    Candidates (in this order):
      <shared storage>/Documents/OrcaRemote      only with 'All files access' (visible for users, survives uninstall)
      Android/data/<package>/files/OrcaRemote    always available, no permission required
    The installation folder (files/app) is never a candidate, as p4a replaces it on every update
    """

    aBases:List[Optional[cPath]] = []
    if OS_CheckPermissions():
        aBases.append(_GetSharedDocumentsBase())
    else:
        Logger.warning('Android GetDataDir: No \'All files access\', user data will not be accessible from outside the app')
    aBases.append(_GetAppExternalBase())

    aTestDirs:List[cPath] = [oBase + uSubDir for oBase in aBases if oBase is not None]

    # First try to find an existing Orca data dir
    for oTestDir in aTestDirs:
        Logger.debug(f'Try to find Orca installations file at: {oTestDir}')
        if (cFileName(oTestDir + 'actions') + 'actions.xml').Exists():
            Logger.debug(f'Found Orca installations file at {oTestDir}')
            return oTestDir

    # Then try to find a dir with the fallback files
    for oTestDir in aTestDirs:
        Logger.debug(f'Try to find Orca installations file (Fallback) at: {oTestDir}')
        if (cFileName(oTestDir + 'actions') + 'actionsfallback.xml').Exists():
            Logger.debug(f'Found Orca installations file (Fallback) at {oTestDir}')
            return oTestDir

    # if we haven't found anything (fresh installation) use the best writable location
    Logger.info('Haven\'t found Orca installations file, using the first writable location')
    for oTestDir in aTestDirs:
        if oTestDir.Create() and oTestDir.IsWriteable():
            Logger.debug(f'Fallback: Using Orca data folder: {oTestDir}')
            return oTestDir

    # if we are here, we failed: use the internal app folder
    oInternal:Optional[cPath] = _GetInternalBase()
    if oInternal is not None:
        oRet:cPath = oInternal + uSubDir
        oRet.Create()
        Logger.error(f'Android GetDataDir: No writable location found, using internal folder {oRet}')
        return oRet
    return cPath()


def GetUserDataPath() -> cPath:
    """ Gets the path to the user folder """
    return Android_GetDataDir()
