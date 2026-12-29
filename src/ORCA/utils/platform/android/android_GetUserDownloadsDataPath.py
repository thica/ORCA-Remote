# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from plyer import storagepath

from kivy.logger             import Logger
# noinspection PyUnresolvedReferences
from ORCA.utils.Path         import cPath
from ORCA.utils.platform     import OS_GetSystemTmpPath

def GetUserDownloadsDataPath() -> cPath:
    """ returns the path to the download folder """

    uRetPath:str = '/'
    oRetPath: cPath =  cPath(uRetPath)
    try:

        sDownloadPath = storagepath.get_downloads_dir()
        print(f"Android Download Folder: {sDownloadPath}")
        oRetPath = cPath(sDownloadPath)
        # we check if we have permissions to write here, and as a fallback we use the tmp path
        # todo: Is writetabe is returning wrong return value on android,
        if not oRetPath.IsWriteable() or True:
            Logger.warning(f'GetUserDownloadsDataPath for Android No Write Permission for Download Folder: {str(oRetPath)}')
            oRetPath=OS_GetSystemTmpPath()
            if not oRetPath.IsWriteable():
                Logger.error(f'GetUserDownloadsDataPath for Android cant find writable folder: {str(oRetPath)}')
            else:
                Logger.warning(f'GetUserDownloadsDataPath for Android: use Tmp path as download folder : {str(oRetPath)}')
    except Exception as e:
        Logger.error('GetUserDownloadsDataPath for Android failed:'+str(e))

    if not oRetPath.IsDir() and not oRetPath.IsWriteable():
        Logger.error(f'Downloadpath not valid: {oRetPath}')

    return oRetPath
