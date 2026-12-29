# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing  import List


def ToStringVersion(iVersion:int) -> str:
    """
    converts an integer representation of a version to a version string

    :rtype: string
    :param int iVersion: The integer representation of a version (eg 6000001 for 6.0.1)
    :return: A string representation of the version
    """

    return f'{iVersion // 1000000}.{(iVersion % 1000000) // 1000}.{iVersion % 1000}'


def ToIntVersion(uVersion:str) -> int:
    """
    converts a version string into a integer version number
    exactly 2 dots (3 sections) are required
    each section must be numeric with 1 to 3 digits
    leading and trailing whitespace is ignored
    eg 1.1.10

    :rtype: int
    :param str uVersion: The string representation of a version
    :return: The integer representation of a version
    :raises ValueError: If uVersion is not a valid version string
    """

    aParts:List[str]=uVersion.strip().split('.')
    aResult:List[int]=[]
    uSection:str

    if len(aParts)!=3:
        raise ValueError(f'Invalid version string, 3 sections required: [{uVersion}]')

    for uSection in aParts:
        if len(uSection)<1 or len(uSection)>3 or not uSection.isascii() or not uSection.isdigit():
            raise ValueError(f'Invalid version string, invalid section [{uSection}]: [{uVersion}]')
        aResult.append(int(uSection))

    return aResult[0]*1000000 +aResult[1]*1000 + aResult[2]
