# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.Globals import Globals
from ORCA.utils.Path        import cPath
from ORCA.vars.Helpers      import GetEnvVar
from ORCA.utils.platform    import OS_GetSystemUserPath

def GetSystemTmpPath() -> cPath:
    """ Gets the path to the tmp folder """
    oPath:cPath

    oPath = cPath(GetEnvVar('TMP'))
    if oPath.Exists():
        return oPath

    oPath = OS_GetSystemUserPath() +'\\AppData\\Local\\Temp'
    if oPath.Exists():
        return oPath

    oPath = Globals.oPathUserDownload+'orcatmp'

    oPath.Create()
    return oPath

