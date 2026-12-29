# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import re

from ORCA.utils.LogError    import LogError
from ORCA.vars.Access       import SetVar
from ORCA.vars.Access       import GetVar
from ORCA.utils.FileName    import cFileName

from ORCA.Globals import Globals

__all__ = ['Var_Save',
           'Var_Load',
           'Var_DeleteCookie',
           'CookieName',
           'GetCookieValue'
          ]

# $cookie(varname) or $cookie(varname|default)
oRegExCookie = re.compile(r'\$cookie\(([|\w\s\[\]\-+]+)\)')


def NormalizeFileName(*,uFileName:str) -> str:
    """
    Removes all invalid characters in a filename

    :param str uFileName: Filename to normalize
    :return: Normalized file name
    """

    uNew=''.join(x for x in uFileName if x.isalnum())
    return uNew

def Var_Save(*,uVarName:str,uPrefix:str) -> None:
    """ Saves a var to a cookie """
    uValue:str      = GetVar(uVarName = uVarName)
    oFN:cFileName   = CookieName(uVarName=uVarName,uPrefix='var_'+uPrefix)
    try:
        with open(str(oFN), 'w', encoding='utf-8') as oFile:
            oFile.write(uValue)
    except Exception as e:
        LogError(uMsg='Var_Save: can\'t save var',oException=e)

def Var_Load(*,uVarName:str, uDefault:str,uPrefix:str) -> str:
    """ loads a var from a cookie """
    oFN:cFileName   = CookieName(uVarName=uVarName,uPrefix='var_'+uPrefix)
    uVarValue:str   = uDefault
    if oFN.Exists():
        try:
            with open(str(oFN), 'r', encoding='utf-8') as oFile:
                uVarValue = oFile.read()
        except UnicodeDecodeError:
            # cookies written by older versions used the platform default encoding
            try:
                with open(str(oFN), 'r') as oFile:
                    uVarValue = oFile.read()
            except Exception as e:
                LogError(uMsg='Var_Load: can\'t load var',oException=e)
        except Exception as e:
            LogError(uMsg='Var_Load: can\'t load var',oException=e)
    SetVar(uVarName = uVarName, oVarValue = uVarValue)
    return uVarValue

def Var_DeleteCookie(*,uVarName:str, uPrefix:str) -> None:
    """ deletes a cookiefile """
    CookieName(uVarName=uVarName,uPrefix='var_'+uPrefix).Delete()

def CookieName(*,uVarName:str,uPrefix:str) -> cFileName:
    """ creates a cookie filename """
    oFnCookie:cFileName = cFileName(Globals.oPathCookie) + f'{uPrefix}_{NormalizeFileName(uFileName=uVarName)}.cok'
    return oFnCookie


def GetCookieValue(uOrgIn:str) -> str:
    """
    Replaces all $cookie(varname) / $cookie(varname|default) in a string by the value stored in the cookie
    A string without a valid $cookie() is returned unchanged
    """
    return oRegExCookie.sub(ReplaceCookieMatch, uOrgIn)

def ReplaceCookieMatch(oMatch:re.Match) -> str:
    """ Returns the cookie value for a single $cookie() match (see GetCookieValue) """
    uVarName:str    = oMatch.group(1)
    uDefault:str    = ''
    if '|' in uVarName:
        uVarName, uDefault = uVarName.split('|', 1)
    return Var_Load(uVarName=uVarName, uDefault=uDefault, uPrefix='')

