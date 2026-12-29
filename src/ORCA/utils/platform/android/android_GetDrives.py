# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Tuple

# noinspection PyUnresolvedReferences
from jnius          import autoclass
# noinspection PyUnresolvedReferences
from jnius          import cast
# noinspection PyUnresolvedReferences
from android        import mActivity
from kivy.logger    import Logger

__all__ = ['GetDrives']

# Volume states, which can be read
aMountedStates:List[str] = ['mounted', 'mounted_ro']


def GetDrives() -> List[Tuple[str, str]]:
    """
    Returns the list of available drives (storage volumes) for the operating system as (path, name)
    On Android: the internal shared storage (/storage/emulated/0) and every mounted SD card / USB drive (/storage/XXXX-XXXX)
    """
    aRet:List[Tuple[str, str]] = []

    try:
        Version = autoclass('android.os.Build$VERSION')
        if Version.SDK_INT >= 30:
            aRet = _GetVolumesStorageManager()
        if not aRet:
            aRet = _GetVolumesExternalFilesDirs()
    except Exception as e:
        Logger.error(f'Android GetDrives: Can\'t get storage volumes: {e}')

    if not aRet:
        # Last resort: at least the primary shared storage
        try:
            Environment = autoclass('android.os.Environment')
            uPath:str = Environment.getExternalStorageDirectory().getAbsolutePath()
            aRet = [(uPath, _GetFallbackName(uPath))]
        except Exception as e:
            Logger.error(f'Android GetDrives: Can\'t get primary storage: {e}')

    Logger.debug(f'Android GetDrives: {aRet}')
    return aRet


def _GetFallbackName(uPath:str) -> str:
    """ A display name, if Android does not deliver one """
    if uPath.startswith('/storage/emulated'):
        return 'Internal storage'
    return uPath.rstrip('/').split('/')[-1]


def _AddVolume(aRet:List[Tuple[str, str]], uPath:str, uName:str) -> None:
    """ Adds a volume, if its path is not in the list yet """
    if uPath and uPath not in [tEntry[0] for tEntry in aRet]:
        aRet.append((uPath, uName or _GetFallbackName(uPath)))


def _GetVolumesStorageManager() -> List[Tuple[str, str]]:
    """ Android 11+: all mounted volumes from the StorageManager, with their display names (e.g. 'SD card') """
    aRet:List[Tuple[str, str]] = []
    try:
        Context = autoclass('android.content.Context')
        oStorageManager = cast('android.os.storage.StorageManager', mActivity.getSystemService(Context.STORAGE_SERVICE))
        aVolumes = oStorageManager.getStorageVolumes()
        for i in range(aVolumes.size()):
            oVolume = aVolumes.get(i)
            if oVolume.getState() not in aMountedStates:
                continue
            oDir = oVolume.getDirectory()
            if oDir is not None:
                uName:str = ''
                try:
                    uName = oVolume.getDescription(mActivity) or ''
                except Exception:
                    pass
                _AddVolume(aRet, oDir.getAbsolutePath(), uName)
    except Exception as e:
        Logger.warning(f'Android GetDrives: StorageManager failed: {e}')
    return aRet


def _GetVolumesExternalFilesDirs() -> List[Tuple[str, str]]:
    """
    Android < 11 (and fallback): the app specific folder exists on every mounted volume
    (<volume>/Android/data/<package>/files), the volume root is the part before /Android/
    """
    aRet:List[Tuple[str, str]] = []
    try:
        aDirs = mActivity.getExternalFilesDirs(None)
        for oDir in aDirs:
            # None for volumes which are currently not available
            if oDir is None:
                continue
            uPath:str = oDir.getAbsolutePath()
            iPos:int  = uPath.find('/Android/')
            if iPos > 0:
                uPath = uPath[:iPos]
            _AddVolume(aRet, uPath, '')
    except Exception as e:
        Logger.warning(f'Android GetDrives: getExternalFilesDirs failed: {e}')
    return aRet
