# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import math
from typing  import Tuple
from typing  import Union
from typing  import Any


def ToFloat(vValue:Union[str,int,float,Any]) -> float:
    """
    converts an item or (unicode) string into a float number
    (0.0) in case of an error, or if the value is not finite (nan / inf)

    :rtype: float
    :param vValue: The string representation of a float number
    :return: The float value
    """

    return ToFloat2(vValue)[0]


def ToFloat2(vValue:Union[str,int,float,Any]) -> Tuple[float,bool]:
    """
    converts a (unicode) string into a float number and returns, if conversion was successful
    (0.0, False) in case of an error, or if the value is not finite (nan / inf)

    :rtype: tuple(float, bool)
    :param vValue: The string representation of a float number
    :return: A tuple of the float value and a boolean value
    """

    fRet:float

    try:
        fRet = float(vValue)
    except Exception:
        return 0.0, False
    # nan / inf are no usable numbers (eg 'nan' from a device with a sensor error)
    if not math.isfinite(fRet):
        return 0.0, False
    return fRet, True
