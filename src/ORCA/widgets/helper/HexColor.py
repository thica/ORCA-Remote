# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                            import List
from kivy.utils                        import get_color_from_hex
from ORCA.vars.Replace                 import ReplaceVars

__all__ = ['GetColorFromHex','GetHexFromColor','aColorUndefined','uColorUndefined']

uColorUndefined:str         = '#00000001'

def GetColorFromHex(uColor:str) -> List[float]:
    """
    Helper function to get a rgba tuple from a hex string
    :param str uColor: HEX representation of a color eg:#00FF0040
    :return: A list in the format (r,g,b,a), where all values are floats between 0 and 1, (return 0,0,0,0.1 in case of an error)
    """

    try:
        aRet = get_color_from_hex(ReplaceVars(uColor.lower()))
    except Exception:
        aRet = get_color_from_hex(uColorUndefined)

    iMissing:int = 4 - len(aRet)
    for i in range(iMissing):
        aRet.append(1.0)
    return aRet


def GetHexFromColor(aColor:List[float]) -> str:
    """
    Helper function to convert a kivy color (List of floats into a HEX string)
    :param List aColor: A list in the format (r,g,b,a), where all values are floats between 0 and 1
    :return: A Hex string (eg #00FF0040)
    """

    try:
        return ''.join('{:02x}'.format(int(x*255)) for x in aColor)
    except Exception:
        return '00000000'


aColorUndefined:List[float]   = GetColorFromHex(uColorUndefined)

