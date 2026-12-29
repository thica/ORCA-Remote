# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import re
from typing               import Dict
from typing               import List
from typing               import Tuple
from typing               import Union
from typing               import Any
from ORCA.utils.LogError  import LogError
from kivy.logger          import Logger


# json escapes of control characters (eg \n) are ambiguous for ToDic (C:\newfolder), so they are written as \uXXXX
oRegExJsonStringEscape = re.compile(r'\\(.)')

dJsonControlEscapes:Dict[str,str] = {'n':'\\u000a', 'r':'\\u000d', 't':'\\u0009', 'b':'\\u0008', 'f':'\\u000c'}

def ToUnicode(vObj:Any) ->str:
    """
    Converts an object into a unicode string

    :rtype: string
    :param vObj: any object to be converted
    :return: A unicode string of vObj
    """

    if isinstance(vObj, dict):
        return DictToUnicode(vObj)

    if isinstance(vObj, str):
        return vObj

    if isinstance(vObj, (bytes, bytearray)):
        return BytesToUnicode(vObj)

    try:
        return str(vObj)
    except Exception as e:
        LogError(uMsg='ToUnicode: str() failed, using repr()',oException=e)

    try:
        return repr(vObj)
    except Exception:
        # default representation, can't fail
        return object.__repr__(vObj)

def DictToUnicode(vObj:Union[Dict[Any,Any],List[Any],Tuple,bool,str,None]) -> str:
    """
    Converts a dict to a (json) string, without the u' prefix for unicode strings
    Strings are escaped, tuples are written as lists, None is written as "none"
    :return: The string representation
    """
    try:

        if isinstance(vObj, dict):
            if len(vObj)==0:
                return '{}'
            uRet='{'
            for vKey, vValue in vObj.items():
                uRet=f'{uRet}{DictToUnicode(vKey)}:{DictToUnicode(vValue)},'
            return uRet[:-1]+'}'
        elif isinstance(vObj, (list, tuple)):
            if len(vObj)>0:
                uRet = '['
                for vItem in vObj:
                    uRet+=DictToUnicode(vItem)+','
                uRet =  uRet[:-1] +']'
                return uRet
            return "[]"
        elif isinstance(vObj, bool):
            return ToUnicode(vObj).lower()
        elif isinstance(vObj, str):
            return DictToUnicode_String(vObj)
        elif vObj is None:
            return '"none"'
        else:
            return ToUnicode(vObj)
    except Exception as e:
        LogError(uMsg='DictToUnicode: Dictionary convert error, using fallback',oException=e)
        return ToUnicode(str(vObj))


def DictToUnicode_StringEscapeMatch(oMatch:re.Match) -> str:
    """
    Replaces a json control character escape (eg \\n) by its unambiguous \\uXXXX form, keeps any other escape

    :param oMatch: The regex match of an escape sequence
    :return: The replacement string
    """
    if oMatch.group(1) in dJsonControlEscapes:
        return dJsonControlEscapes[oMatch.group(1)]
    return oMatch.group(0)


def DictToUnicode_String(uValue:str) -> str:
    """
    Converts a string into a quoted json string (quotes, backslashes and control characters escaped, non ascii characters kept)

    :param uValue: The string to convert
    :return: The json string
    """
    return oRegExJsonStringEscape.sub(DictToUnicode_StringEscapeMatch, json.dumps(uValue, ensure_ascii=False))


def BytesToUnicode(byValue:Union[bytes,bytearray]) -> str:
    """
    Decodes bytes into a unicode string: utf-8, then cp1252 (windows western), then latin-1 (never fails)

    :param byValue: The bytes to decode
    :return: The decoded string
    """

    uRet:str

    try:
        return byValue.decode('utf-8')
    except UnicodeDecodeError:
        pass

    try:
        uRet = byValue.decode('cp1252')
        Logger.debug('ToUnicode: Bytes are not utf-8, decoded as cp1252')
        return uRet
    except UnicodeDecodeError:
        pass

    Logger.debug('ToUnicode: Bytes are not utf-8 / cp1252, decoded as latin-1')
    return byValue.decode('latin-1')
