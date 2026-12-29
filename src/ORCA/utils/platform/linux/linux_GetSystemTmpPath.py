# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.Globals import Globals
from ORCA.utils.Path        import cPath
from ORCA.vars.Helpers      import GetEnvVar


import os

from ORCA.utils.Path   import cPath
from ORCA.vars.Helpers import GetEnvVar


def GetSystemTmpPath() -> cPath:
    """ Gets the path to a writable tmp folder """

    def IsUsable(uPath:str) -> bool:
        return bool(uPath) and os.path.isdir(uPath) and os.access(uPath, os.W_OK | os.X_OK)

    uBase:str = ''

    for uEnvVar in ('TMPDIR', 'TEMP', 'TMP'):
        uPath:str = GetEnvVar(uEnvVar)
        if IsUsable(uPath):
            uBase = uPath
            break

    if not uBase:
        for uPath in ('/tmp', '/var/tmp'):
            if IsUsable(uPath):
                uBase = uPath
                break

    if not uBase:
        # last resort: user cache folder
        uBase = os.environ.get('XDG_CACHE_HOME') or os.path.join(os.path.expanduser('~'), '.cache')

    oPath:cPath = cPath(os.path.join(uBase, 'orca_tmp'))
    oPath.Create()
    return oPath
