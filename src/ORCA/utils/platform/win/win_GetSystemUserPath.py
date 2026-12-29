# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path import dirname, expanduser
from ORCA.utils.Path         import cPath
from ORCA.utils.FileName     import cFileName

def GetSystemUserPath() -> cPath:
    """
    Returns the Operation System User Path
    """

    uUserPath:str = expanduser('~')
    oCheckFile = cFileName(cPath(uUserPath))
    oCheckFile=oCheckFile+"NTUSER.DAT"

    if not oCheckFile.Exists():
        uUserPath = dirname(uUserPath)

    return cPath(uUserPath)
