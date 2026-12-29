# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import os.path as path
from ORCA.utils.Path         import cPath

def GetSystemUserPath() -> cPath:
    """
    Returns the Operation System User Path
    """

    return cPath(path.expanduser('~'))
