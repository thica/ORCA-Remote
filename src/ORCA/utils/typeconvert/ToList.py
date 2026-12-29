# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import ast
import json
import re
from typing                            import List
from typing                            import Tuple
from typing                            import Union
from typing                            import Any
from ORCA.utils.typeconvert.ToUnicode  import ToUnicode
from ORCA.utils.typeconvert.ToDic      import oRegExJsonEvidence


# int or float as written in json / python, no leading zeros (eg 0123 stays text), no nan / inf
oRegExNumber = re.compile(r'[+-]?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?')


def ToList(vValue:Union[str,List,Tuple,None]) -> List:
    """
    converts a (unicode) string into a list
    Accepts python and json syntax and a tolerant syntax, eg:
    '', '""', '"[]"', 'u[]', '["value", value]', '"u['value', value]"', 'value1, "value2"'

    Python / json syntax keeps types and nesting (eg device results)
    Otherwise items are split at commas outside of quotes and brackets:
    quoted items are always text, unquoted items are converted to number / bool if unambiguous

    :param vValue: A string representation of a list (or a list / tuple)
    :return: The list
    """

    uString:str
    aRet:Union[List,None]

    if vValue is None:
        return []
    if isinstance(vValue, list):
        return vValue
    if isinstance(vValue, tuple):
        return list(vValue)

    uString = ToList_UnwrapQuotes(ToUnicode(vValue).strip())
    if uString[:2] in ('u[', 'U['):
        uString = uString[1:]

    # strict: keeps types and nesting. Not for raw backslashes (eg C:\newfolder), as json / python would decode them
    if '\\' not in uString or oRegExJsonEvidence.search(uString):
        aRet = ToList_Strict(uString)
        if aRet is not None:
            return aRet

    # tolerant: anything else
    if uString.startswith('[') and uString.endswith(']'):
        uString = uString[1:-1].strip()
    if uString == '':
        return []
    return ToList_SplitTolerant(uString)


def ToList_Strict(uString:str) -> Union[List,None]:
    """
    Parses a list in json or python syntax

    :param uString: The string representation of a list
    :return: The list, or None if the string is not a list in json / python syntax
    """

    vRet:Any

    try:
        vRet = json.loads(uString)
    except Exception:
        try:
            vRet = ast.literal_eval(uString)
        except Exception:
            return None

    if isinstance(vRet, list):
        return vRet
    if isinstance(vRet, tuple):
        return list(vRet)
    return None


def ToList_UnwrapQuotes(uString:str) -> str:
    """
    Removes outer quotes, if they wrap a whole list (eg "[a,b]", "u[a,b]") or nothing ('""')
    A quoted single value (eg "1") is kept, so that it stays text

    :param uString: The string to unwrap
    :return: The unwrapped string
    """

    uInner:str

    while len(uString) >= 2 and uString[0] in '"\'' and uString[-1] == uString[0] and uString[0] not in uString[1:-1]:
        uInner = uString[1:-1].strip()
        if uInner == '' or uInner.startswith('[') or uInner[:2] in ('u[', 'U['):
            uString = uInner
        else:
            break
    return uString


def ToList_SplitTolerant(uString:str) -> List:
    """
    Splits a string at commas outside of quotes and outside of nested brackets

    :param uString: The string to split (without outer brackets)
    :return: The list of items
    """

    aRet:List = []
    uCurrent:str = ''
    uQuote:str = ''
    iDepth:int = 0
    uChar:str

    for uChar in uString:
        if uQuote:
            if uChar == uQuote:
                uQuote = ''
        elif uChar in '"\'':
            uQuote = uChar
        elif uChar in '[{(':
            iDepth += 1
        elif uChar in ']})':
            iDepth -= 1
        elif uChar == ',' and iDepth == 0:
            aRet.append(ToList_StripItem(uCurrent))
            uCurrent = ''
            continue
        uCurrent += uChar

    # a trailing comma (eg [a, b,]) does not add an empty item
    if uCurrent.strip() != '' or len(aRet) == 0:
        aRet.append(ToList_StripItem(uCurrent))
    return aRet


def ToList_StripItem(uItem:str) -> Union[str,int,float,bool]:
    """
    Strips whitespace, an optional u prefix and matching quotes from a single list item
    Quoted items are always text, unquoted items are converted to number / bool if possible

    :param uItem: The raw item
    :return: The item
    """

    uItem = uItem.strip()
    if len(uItem) >= 3 and uItem[0] in 'uU' and uItem[1] in '"\'' and uItem[-1] == uItem[1]:
        uItem = uItem[1:]
    if len(uItem) >= 2 and uItem[0] in '"\'' and uItem[-1] == uItem[0]:
        return uItem[1:-1]
    return ToList_ConvertUnquotedItem(uItem)


def ToList_ConvertUnquotedItem(uItem:str) -> Union[str,int,float,bool]:
    """
    Converts an unquoted item into int, float or bool, if unambiguous. Anything else stays text

    :param uItem: The unquoted item
    :return: The converted item
    """

    oMatch:Union[re.Match,None]

    if uItem in ('true', 'True'):
        return True
    if uItem in ('false', 'False'):
        return False
    oMatch = oRegExNumber.fullmatch(uItem)
    if oMatch:
        if oMatch.group(2) or oMatch.group(3):
            return float(uItem)
        return int(uItem)
    return uItem
