# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path import sep,  isdir, expanduser
from os import walk
from typing import List


# noinspection PyListCreation
def GetDrives() -> List:
    """
    Returns the list of available drives for the operating system
    """
    aDrives = []
    aDrives.append((expanduser('~'), '~/'))
    uVol = sep + 'Volume'
    if isdir(uVol):
        for uDrive in next(walk(uVol))[1]:
            aDrives.append((uVol + sep + uDrive, uDrive))
    return aDrives