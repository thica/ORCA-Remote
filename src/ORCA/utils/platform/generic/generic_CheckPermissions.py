# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

# from ORCA.utils.platform import OS_GetUserDataPath
from ORCA.utils.platform import OS_GetUserDownloadsDataPath
from ORCA.Globals import Globals


def CheckPermissions() -> bool:
    """ We assume to have all permissions, as long we do not have OS specific code"""

    from kivy.logger import Logger

    Logger.debug(f'Generic: CheckPermissions: In: {Globals.oPathUserDownload}')

    if Globals.oPathUserDownload is None:
        Globals.oPathUserDownload=OS_GetUserDownloadsDataPath()

    return Globals.oPathUserDownload.IsWriteable()
