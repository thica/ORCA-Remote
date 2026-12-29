# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.utils.platform                   import OS_GetInstallationDataPath
from kivy.logger             import Logger
from ORCA.utils.Path         import cPath

def GetSystemTmpPath() -> cPath:
    """ returns the path to the temp folder """
    """ temporary solution """

    try:
        oRetPath:cPath = OS_GetInstallationDataPath() + 'orcatmp'
        oRetPath.Create()
        print(f"Android Tmp Folder (Fake): {str(oRetPath)}")
    except Exception as e:
        Logger.error('GetSystemTmpPath for Android failed:'+str(e))

    return oRetPath
