# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.Globals import Globals
from ORCA.utils.Path         import cPath


def GetUserDataPath() -> cPath:
    """ Gets the path to the user folder """
    return cPath(Globals.oApp.user_data_dir)
