# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                            import Union
from ORCA.utils.typeconvert.ToUnicode  import ToUnicode


def ToBool(vValue:Union[str,int,float]) -> bool:
    """
    converts a (unicode) string into a bool

    :rtype: bool
    :param  vValue: The representation of a boolean value:
                    strings: 1/true/yes/on are True (case independent, surrounding whitespace ignored), anything else is False
                    numbers: anything but 0 is True
    :return: The boolean value
    """

    uString:str

    if isinstance(vValue,bool):
        return vValue

    if isinstance(vValue,(int,float)):
        return vValue != 0

    uString=ToUnicode(vValue).strip().lower()
    # same true states as the kivy config parser
    return uString in ['1', 'true', 'yes', 'on']
