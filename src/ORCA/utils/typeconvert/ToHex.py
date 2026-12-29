# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.utils.LogError  import LogError


def ToHex(iInt:int,iLen:int=2)->str:
    """
    Converts an integer to a hex string with exactly iLen digits (lower case)
    Values out of range (negative, or too large for iLen digits) are limited to the range and logged

    :param iInt: Integer value to convert
    :param iLen: Optional: output len, default = 2
    :return: The Hex String
    """

    iMax:int = 16**iLen - 1

    if iInt < 0 or iInt > iMax:
        LogError(uMsg=f'ToHex: Value {iInt} out of range for {iLen} hex digits, limiting it')
        if iInt < 0:
            iInt = 0
        else:
            iInt = iMax
    return f'{iInt:0{iLen}x}'
