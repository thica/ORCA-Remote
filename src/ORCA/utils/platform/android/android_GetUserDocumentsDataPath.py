# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from plyer import storagepath

from kivy.logger             import Logger
# noinspection PyUnresolvedReferences
from ORCA.utils.Path         import cPath
from ORCA.utils.platform     import OS_GetSystemTmpPath

def GetUserDocumentsDataPath() -> cPath:
    """ returns the path to the download folder """

    uRetPath:str = '/'
    oRetPath: cPath =  cPath(uRetPath)
    try:

        sDocumentsPath = storagepath.get_documents_dir()
        print(f"Android Document Folder: {sDocumentsPath}")
        oRetPath = cPath(sDocumentsPath)
        # we check if we have permissions to write here, and as a fallback we use the tmp path
        if not oRetPath.IsWriteable():
            Logger.error(f'GetUserDocumentsDataPath for Android No Write Permission for Documents Folder: {str(oRetPath)}')
    except Exception as e:
        Logger.error('GetUserDocumentsDataPath for Android failed:'+str(e))

    return oRetPath
