# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing             import Dict
from typing             import Iterable
from ORCA.vars.Access   import SetVar

__all__ = ['BuildSettingOptionList','BuildSettingOptionListDict','BuildSettingOptionListVar','BuildSettingOptionListDictVar']

def BuildSettingOptionList(aArray:Iterable[str]) -> str:
    """
    Little helper function to create a json option list
    """
    uToken:str
    uValueString:str=''
    for uToken in aArray:
        uValueString+=f'"{uToken}",'
    return uValueString[:-1]

def BuildSettingOptionListVar(aArray:Iterable[str],uDestVar:str) -> str:
    """
    Little helper function to create a json option list
    """
    uValueString = f'[{BuildSettingOptionList(aArray)}]'
    SetVar(uDestVar,uValueString)
    return uValueString


def BuildSettingOptionListDict(dArray:Dict[str,str]) -> str:
    """
    Little helper function to create a json option list
    """
    uToken:str
    uValueString:str=''
    for uToken in dArray:
        uValueString+='\"'+dArray[uToken]+" ["+uToken+"]" +'\",'
    return uValueString[:-1]

def BuildSettingOptionListDictVar(dArray:Dict[str,str],uDestVar:str) -> str:
    """
    Little helper function to create a json option list
    """
    uValueString = f'[{BuildSettingOptionListDict(dArray)}]'
    SetVar(uDestVar, uValueString)
    return uValueString
