# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path                 import sep, expanduser
from kivy.logger             import Logger
from ORCA.utils.platform     import OS_ToPath
from ORCA.utils.Path         import cPath


def GetUserDownloadsDataPath() -> cPath:
    """ returns the path to the download folder """
    oRetPath = cPath(OS_ToPath(expanduser('~') + sep + 'Downloads'))
    Logger.debug(f'Download Folder  = {oRetPath}')

    if oRetPath.Exists():
        return oRetPath

    Logger.error(f'Downloadpath not valid: {oRetPath}')
    return cPath('')


#todo: enable as soon we can use the new toolchain
'''
from plyer                   import storagepath
from kivy.logger             import Logger
from ORCA.utils.Path         import cPath

def GetUserDownloadsDataPath():
    """ returns the path to the download folder """
    uRetPath=u"/"
    try:
        uRetPath = storagepath.get_downloads_dir
        Logger.debug('Android Download Folder = '+uRetPath)
    except Exception as e:
        Logger.error('GetUserDownloadsDataPath for Android failed:'+str(e))
    oRetPath = cPath(uRetPath)

    if not oRetPath.IsDir():
        Logger.error(f'Android Download path not valid: {oRetPath}')

    return oRetPath
'''
