# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.utils.Path import cPath
from ORCA.utils.platform.linux.linux_GetUserDataPath import GetUserDataPath as Linux_GetUserDataPath


def GetUserDataPath() -> cPath:
    """ Gets the path to the user folder """
    return Linux_GetUserDataPath()
