# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import ast
import json
import re
from demjson3             import decode as demjson_decode
from typing               import Dict
from typing               import List
from typing               import Union
from typing               import Any
from typing               import cast
from ORCA.utils.LogError  import LogError
from ORCA.utils.LogError  import LogErrorSmall
from kivy.logger          import Logger

# Unambiguous json escapes: \" \\ \/ and \uXXXX. Any other backslash is ambiguous (eg C:\newfolder)
oRegExJsonEscape = re.compile(r'\\(["\\/]|u[0-9a-fA-F]{4})|\\')

# Evidence for machine generated json: \\ \uXXXX \/ are (nearly) never written by humans in raw paths
oRegExJsonEvidence = re.compile(r'\\\\|\\u[0-9a-fA-F]{4}|\\/')

# Placeholder for protected backslashes, while parsing
uBackslashPlaceholder:str = '***BaCkSlAsH***'

def ToDic(uString:Union[str,Dict,List]) -> Dict:
    """
    converts a (unicode) string into a dict

    This is complex by purpose, as we might face "invalid" dic strings, from devices or by the system
    eg quotes/double quotes
    eg backslashes in windows paths
    So different parsers are tried

    :rtype: dict
    :param uString: The string representation of a dict
    :return: The dict
    """

    dRet:Dict[Any,Any]
    uString2: str
    bDoubleBack:bool

    if isinstance(uString, list):
        if len(uString):
            Logger.debug(f'ToDic: List given instead of dict, using first of {len(uString)} elements: {uString}')
            uString = uString[0]
        else:
            return {}

    if isinstance(uString, dict):
        return uString

    if uString=='' or uString=='{}':
        return {}

    try:
        if oRegExJsonEvidence.search(uString):
            # machine generated json (eg from devices): trust strict json, if valid (then \n is a newline)
            dRet = ToDic_jsonloads(uString)
            if dRet is not None:
                return dRet

        for iPass in range(3):
            bDoubleBack = False
            uString2 = cast(str, uString)

            if iPass == 0:
                if '\\' in uString2:
                    uString2 = ToDic_ProtectBackslash(uString2)
                    bDoubleBack = True

            if iPass == 2:
                #unsafe fallback
                uString2 = uString2.replace('\'', '"')

            dRet = ToDic_jsonloads(uString2)
            if dRet is None:
                dRet = ToDic_jsonloads_philippshack(uString2)
            if dRet is None:
                dRet = ToDic_demjson(uString2)
            if dRet is None:
                dRet = ToDic_astliteraleval(uString2)
            if dRet is not None:
                if bDoubleBack:
                    DictUnescapeBackslash(dRet)
                return dRet

        LogError(uMsg=f'ToDic: can\'t convert string to dic:{uString}')
        return {}

    except Exception as e:
        LogErrorSmall(uMsg='ToDic: Dictionary convert error',oException=e)
        LogErrorSmall(uMsg=uString)
    return {}

def ToDic_ProtectBackslashMatch(oMatch:re.Match) -> str:
    """
    Keeps an unambiguous json escape, replaces any other backslash by a placeholder

    :param oMatch: The regex match of a backslash (with or without an unambiguous json escape)
    :return: The replacement string
    """
    if oMatch.group(1):
        return oMatch.group(0)
    return uBackslashPlaceholder


def ToDic_ProtectBackslash(uString:str) -> str:
    """
    Replaces all ambiguous backslashes by a placeholder, to keep windows paths (eg C:\\newfolder) as they are
    Unambiguous json escapes (\\" \\\\ \\/ \\uXXXX) are kept, so that the parser can decode them

    :param uString: The string to protect
    :return: The protected string
    """
    return oRegExJsonEscape.sub(ToDic_ProtectBackslashMatch, uString)

def ToDic_CheckResult(vValue:Any) -> Union[Dict,None]:
    """
    Checks the result of a ToDic parser and returns it only, if it is (or contains) a dict

    :param vValue: The result of a parser
    :return: A dict, or None if the parser result can't be used as a dict
    """

    uInner:str

    if isinstance(vValue, dict):
        return vValue

    if isinstance(vValue, str):
        # double encoded json: a dict, encoded as a json string (eg Philips Hue)
        uInner = vValue.strip()
        if uInner.startswith('{'):
            Logger.debug(f'ToDic: Double encoded dict string found, decoding again: {uInner}')
            return ToDic(uInner)
        return None

    if isinstance(vValue, list):
        # eg faulty discover results: a dict, embedded in a list
        if len(vValue) > 0 and isinstance(vValue[0], dict):
            Logger.debug(f'ToDic: List string given instead of dict, using first of {len(vValue)} elements: {vValue}')
            return vValue[0]
        return None

    return None

def ToDic_jsonloads(uString:str) ->  Union[Dict,None]:
    """
    ToDic parser: strict json

    :param uString: The string to parse
    :return: A dict, or None if the string can't be parsed
    """

    try:
        return ToDic_CheckResult(json.loads(uString))
    except Exception:
        return None


def ToDic_jsonloads_philippshack(uString:str) ->  Union[Dict,None]:
    """
    ToDic parser: json, after repairing the invalid formatted json strings of Philips Hue

    :param uString: The string to parse
    :return: A dict, or None if the string can't be parsed
    """

    try:
        # Hacky, Philipps Hue return invalid formatted json string
        return ToDic_CheckResult(json.loads(uString.replace('}"}', '}}').replace('"{"', '{"').replace('"}",', '"},').replace('"}}",', '"}},')))
    except Exception:
        return None

def ToDic_demjson(uString:str) ->  Union[Dict,None]:
    """
    ToDic parser: tolerant json (demjson)

    :param uString: The string to parse
    :return: A dict, or None if the string can't be parsed
    """

    try:
        return ToDic_CheckResult(demjson_decode(uString))
    except Exception:
        return None


def ToDic_astliteraleval(uString:str) ->  Union[Dict,None]:
    """
    ToDic parser: python literal syntax

    :param uString: The string to parse
    :return: A dict, or None if the string can't be parsed
    """

    try:
        return ToDic_CheckResult(ast.literal_eval(uString))
    except Exception:
        return None


def DictUnescapeBackslash(dDict:Dict[str,Any]) -> None:
    """
    Unescapes previous escapes backslashes in dict strings
    :param dict dDict:
    """
    uKey:str
    vValue:Any

    try:
        for uKey, vValue in dDict.items():
            dDict[uKey] = UnescapeBackslashValue(vValue)
    except Exception as e:
        LogError(uMsg='DictUnescapeBackslash',oException=e)


def UnescapeBackslashValue(vValue:Any) -> Any:
    """
    Unescapes previous escaped backslashes in a value of any type (str, dict, list, tuple), recursively
    :param vValue: The value to unescape
    :return: The unescaped value (dicts and lists are changed in place)
    """
    uKey:str
    iIndex:int

    if isinstance(vValue, str):
        return vValue.replace(uBackslashPlaceholder, '\\')
    if isinstance(vValue, dict):
        for uKey in vValue:
            vValue[uKey] = UnescapeBackslashValue(vValue[uKey])
        return vValue
    if isinstance(vValue, list):
        for iIndex in range(len(vValue)):
            vValue[iIndex] = UnescapeBackslashValue(vValue[iIndex])
        return vValue
    if isinstance(vValue, tuple):
        return tuple(UnescapeBackslashValue(vElem) for vElem in vValue)
    return vValue
