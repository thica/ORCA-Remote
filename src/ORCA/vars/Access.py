# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Any
from typing import Dict

from ORCA.vars.Links        import TriggerLinkActions
from ORCA.vars.Replace      import ReplaceVars
from ORCA.utils.typeconvert import ToUnicode
import ORCA.vars.Globals
from ORCA.Globals           import Globals

__all__ = ['DelVar',
           'GetVar',
           'SetDefVar',
           'SetVar',
           'AddArrayVar',
           'ExistLVar',
           'ExistVar',
           'SetVarWithOutVarTranslation'
          ]

def _SetVarSub(uVarName:str, oVarValue:Any) -> None:
    """
    Sub Routine to set a value to a variable. internal use only. Triggers will be executed on a change

    :param string uVarName: Variable name to use
    :param Any oVarValue: Value to set, usually a unicode string, can be any other object
    """
    if '$var(' in uVarName:
        uVarName = ReplaceVars(uVarName)
    if isinstance(oVarValue, (int,float)):
        # numbers are stored as text, otherwise $var() can't replace them
        oVarValue = ToUnicode(oVarValue)
    NewValue = oVarValue
    OldValue = ORCA.vars.Globals.dUserVars.get(uVarName)
    ORCA.vars.Globals.dUserVars[uVarName] = NewValue

    from kivy.logger import Logger
    if uVarName!="LOCALTIME":
        if len(NewValue)<200:
            Logger.debug(f'Setting Var "{uVarName}" with value "{NewValue}"')
        else:
            Logger.debug(f'Setting Var "{uVarName}" with value "{NewValue[:200]}..."')

    if "$var(" in NewValue:
        NewValue=ReplaceVars(NewValue)

    if OldValue != NewValue:
        TriggerLinkActions(uVarName=uVarName)

def SetDefVar(uVarName:str, uVarValue:str, dArray:Dict[str,str]) -> None:
    """
    Sets a definition variable
    :param str uVarName: The name of the definition variable
    :param str uVarValue: The value for the definition variable
    :param dict dArray: The array which holds all definition vars for this context
    """
    dArray[uVarName] = uVarValue

def SetVar(uVarName:str, oVarValue:Any, uContext:str='') -> None:
    """
    Sets a specific variable with a given value.

    :param str uVarName: Variable name to use. This can be a variable as well
    :param object oVarValue: Value to set, usually a unicode string, can be any other object.
    If you pass a dict, then for each dict member a varname with its value will get assigned (the dict member names will be separated by an underscore)
    If you pass a list or tuple, then for each list member a varname with its value will get assigned as an array [x] where x starts with 0)
    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name
    """

    SetVarWithOutVarTranslation(ReplaceVars(uVarName), oVarValue, uContext)

def SetVarWithOutVarTranslation(uVarName:str, oVarValue:Any, uContext:str='') -> None:
    """
    Sets a specific variable with a given value.

    :param str uVarName: Variable name to use. This can't be a variable
    :param oVarValue: Value to set, usually a unicode string, can be any other object.
    If you pass a dict, then for each dict member a varname with its value will get assigned (the dict member names will be separated by an underscore)
    If you pass a list or tuple, then for each list member a varname with its value will get assigned as a array [x] where x starts with 0)
    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name
    """

    uRealVarName:str = uContext + uVarName

    if isinstance(oVarValue, str):
        _SetVarSub(uVarName = uRealVarName, oVarValue = oVarValue)
        return

    if type(oVarValue) == dict:
        for uKey in oVarValue:
            _SetVarSub(uVarName = uRealVarName + '_' + uKey, oVarValue = oVarValue[uKey])
        return

    if type(oVarValue) == list or type(oVarValue) == tuple:
        for iIndex, vValue in enumerate(oVarValue):
            if not isinstance(vValue, (str,dict,list,tuple)):
                vValue = ToUnicode(vValue)
            SetVarWithOutVarTranslation(uVarName = f'{uVarName}[{iIndex}]', oVarValue = vValue, uContext = uContext)
        return
    _SetVarSub(uVarName = uRealVarName, oVarValue = oVarValue)


def DelVar(uVarName:str, uContext:str='') -> None:
    """
    Deletes a variable from the internal storage. This will not trigger a var link action by purpose. No error of warning is raised if the var does not exist

    :param str uVarName: The variable, which should be deleted
    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name
    """
    if uContext + uVarName in ORCA.vars.Globals.dUserVars:
        del ORCA.vars.Globals.dUserVars[uContext + uVarName]


def GetVar(uVarName:str, uContext:str='') -> str:
    """
    Returns the value of a variable. Returns an empty string, if the variable does not exist

    :param str uVarName: The variable name from where the value should get returned. Can a variable name itself
    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name
    :return: The variable value assigned to the variable. Usually a string, but can be an object as well
    """

    if uVarName=='':
        return ''

    return ORCA.vars.Globals.dUserVars.get(uContext + ReplaceVars(uVarName),'')

def ExistLVar(uVarName:str) -> bool:
    """
    Checks, if a language Var exists

    :param str uVarName: The language variable name to check
    :return: True/False, depends of the language var exists
    """

    return Globals.oLanguage.dIDToString.get(uVarName) is not None


def ExistVar(uVarName:str,  uContext:str='') -> bool:
    """
    Checks, if a Var exists

    :param str uVarName: The variable name to check
    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name
    :return: True/False, depends of the var exists
    """
    return ORCA.vars.Globals.dUserVars.get(uContext + ReplaceVars(uVarName)) is not None


def AddArrayVar(uVarName:str,  oVarValue:Any, uContext:str='') -> None:
    """
    Appends a var to an array

    :param str uVarName: The base var name

    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name

    :return: True/False, depends of the var exists
    """
    uRealVarName: str = uContext + uVarName
    i:int
    for i in range(10000):
        uVarName=f'{uRealVarName}_[{str(i)}]'
        if ORCA.vars.Globals.dUserVars.get(uVarName) == None:
            break
    _SetVarSub(uVarName=uVarName, oVarValue=oVarValue)
    return None
