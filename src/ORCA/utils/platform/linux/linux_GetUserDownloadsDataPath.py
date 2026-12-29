# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                            import Logger
from ORCA.utils.Path                        import cPath
from ORCA.utils.platform.linux.linux_GetPlaces  import GetDownloadFolder

def GetUserDownloadsDataPath() -> cPath:
    """ returns the path to the download folder """

    oPath:cPath=GetDownloadFolder()
    Logger.debug(f'Linux Download Folder  = {oPath}')

    if not oPath.IsDir():
        Logger.error(f'Downloadpath not valid: {oPath}')
    return oPath

