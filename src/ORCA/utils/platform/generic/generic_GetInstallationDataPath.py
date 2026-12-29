# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import sys
from ORCA.utils.Path         import cPath


def GetInstallationDataPath() -> cPath:
    """ Gets the path to the folder where the installer places the ORCA files"""

    return cPath().ImportFullPath(uFnFullName=sys.argv[0])
