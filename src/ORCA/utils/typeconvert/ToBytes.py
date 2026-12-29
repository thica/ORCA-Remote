# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                            import Union
from typing                            import Any
from ORCA.utils.LogError               import LogError
from kivy.logger                       import Logger
from ORCA.utils.typeconvert.ToUnicode  import ToUnicode


def ToBytes(vValue:Union[str,bytes,bytearray,None,Any]) -> bytes:
    """
    Converts a string to bytes (utf-8). Always returns bytes

    :param vValue: input string (bytes / bytearray are passed through, other types are converted to text, None to b'')
    :return: The bytes string
    """

    if isinstance(vValue, bytes):
        return vValue
    if isinstance(vValue, bytearray):
        return bytes(vValue)
    if vValue is None:
        Logger.warning('ToBytes: None given, using empty bytes')
        return b''
    if not isinstance(vValue, str):
        Logger.warning(f'ToBytes: {type(vValue).__name__} given instead of string, converting to text: {vValue}')
        vValue = ToUnicode(vValue)

    try:
        return vValue.encode('utf-8')
    except UnicodeEncodeError as e:
        LogError(uMsg='ToBytes: Invalid characters, replacing them by ?', oException=e)
        return vValue.encode('utf-8', errors='replace')
