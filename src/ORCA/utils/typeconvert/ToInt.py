# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing  import Union


def ToInt(vValue:Union[str,float]) -> int:
    """
    converts a (unicode) string into an integer
    float values (also as string, eg '1.9' or '1e3') are truncated towards zero
    (0) in case of an error

    :rtype: int
    :param string|float vValue: The string representation of an integer number
    :return: The integer value
    """
    try:
        return int(vValue)
    except Exception:
        pass
    try:
        # eg '1.0' or '1e3': truncated like a float input
        return int(float(vValue))
    except Exception:
        return 0
