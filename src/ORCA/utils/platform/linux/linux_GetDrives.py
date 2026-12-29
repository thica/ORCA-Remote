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
    aDrives.append((sep, sep))
    aDrives.append((expanduser('~'), '~/'))
    uPlaces = (sep + 'mnt', sep + 'media')
    for uPlace in uPlaces:
        if isdir(uPlace):
            for uDirectory in next(walk(uPlace))[1]:
                aDrives.append((uPlace + sep + uDirectory, uDirectory))
    return aDrives