# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

# import os

from os.path                 import commonpath
from os.path                 import realpath
import re

from ORCA.utils.platform     import OS_ToPath

__all__ = ['AdjustPathToOs','IsArchiveNameSafe','IsInsideFolder']


def AdjustPathToOs(*,uPath: str) ->str:
    """
    Adjust a path to an OS specific syntax

    :param uPath: Path to convert to OS syntax
    :return: Adjusted Path
    """

    if uPath:
        return OS_ToPath(uPath)
    return uPath

def IsInsideFolder(*,uFolder:str, uFile:str) -> bool:
    """
    Checks, if a file (or folder) is located within a folder (after resolving '..' and links)
    Used for unpacking archives: an archive must never write outside of its target folder

    :param uFolder: The folder
    :param uFile: The file / folder to check
    :return: True, if the file is inside the folder
    """

    uFolderReal:str = realpath(uFolder)
    uFileReal:str   = realpath(uFile)
    try:
        return commonpath([uFolderReal, uFileReal]) == uFolderReal
    except ValueError:
        # eg different drives on Windows
        return False

def IsArchiveNameSafe(*,uName:str) -> bool:
    """
    Checks a file name within an archive (zip, tar): it must be relative and must not leave the target folder by '..'
    Names with backslashes are checked like names with slashes

    :param uName: The name within the archive
    :return: True, if the name is safe to unpack
    """

    uTmp:str = uName.replace('\\', '/')
    if uTmp.startswith('/'):
        return False
    # a drive letter (eg C:/...)
    if re.match(r'^[A-Za-z]:', uTmp):
        return False
    if '..' in uTmp.split('/'):
        return False
    return True
