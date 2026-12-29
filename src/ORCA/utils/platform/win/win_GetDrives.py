# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path import sep,  isdir
from typing import List
from typing import Tuple
from typing import Callable
from ctypes import windll, create_unicode_buffer, Array, c_wchar
import string

def GetDrives() -> List[Tuple[str,str]]:
    """
    Returns the list of available drives for the operating system
    """
    aDrives:List[Tuple[str,str]] = []
    iBitmask:int = windll.kernel32.GetLogicalDrives()
    uLetter:str
    oName:Array[c_wchar]
    uDrive:str
    GetVolumeInformationW:Callable = windll.kernel32.GetVolumeInformationW
    for uLetter in string.ascii_uppercase:
        if iBitmask & 1:
            oName = create_unicode_buffer(64)
            # get name of the drive
            uDrive = uLetter + ':'
            GetVolumeInformationW(uDrive + sep, oName, 64, None,None, None, None, 0)
            if isdir(uDrive):
                aDrives.append((uDrive, oName.value))
        iBitmask >>= 1
    return aDrives