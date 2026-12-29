# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path                 import sep, expanduser
from kivy.logger             import Logger
from ORCA.utils.platform     import OS_ToPath
from ORCA.utils.Path         import cPath


def GetUserDocumentsDataPath() -> cPath:
    """ returns the path to the documents folder
        This dows not work properly on UNIX as the Documents folder
        is language specific and there is no common rule for it
    """

    oRetPath = cPath(OS_ToPath(expanduser('~') + sep + 'Documents'))
    Logger.debug(f'Generic Documents Folder  = {oRetPath}')

    if not oRetPath.Exists():
        oRetPath.Create()

    if oRetPath.Exists():
        return oRetPath

    Logger.error(f'Documentpath not valid: {oRetPath}')
    return cPath('')


