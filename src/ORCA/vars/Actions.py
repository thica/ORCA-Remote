# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Tuple
from typing import Union
from datetime import datetime
from datetime import timedelta
import re

from kivy.logger            import Logger

from ORCA.vars.Access       import SetVar
from ORCA.vars.Access       import SetVarWithOutVarTranslation
from ORCA.vars.Access       import  ExistVar
from ORCA.vars.Access       import GetVar
from ORCA.vars.Replace      import ReplaceVars
from ORCA.vars.Helpers      import Round, Find_nth_Character
from ORCA.utils.LogError    import LogError
from ORCA.utils.typeconvert import ToFloat
from ORCA.utils.typeconvert import ToUnicode
from ORCA.utils.typeconvert import ToInt
from ORCA.utils.FileName    import cFileName

import ORCA.vars.Globals
from ORCA.Globals import Globals

__all__ = ['Var_Concatenate',
           'Var_Decrease',
           'Var_DelArray',
           'Var_Divide',
           'Var_Find',
           'Var_Format',
           'Var_FromVar',
           'Var_GetArray',
           'Var_GetArrayEx',
           'Var_Hex2Int',
           'Var_HexStringToString',
           'Var_Increase',
           'Var_Int2Hex',
           'Var_Invert',
           'Var_Len',
           'Var_LoadFile',
           'Var_LowerCase',
           'Var_Multiply',
           'Var_Part',
           'Var_Power',
           'Var_Round',
           'Var_StringToHexString',
           'Var_StringToTime',
           'Var_ToVar',
           'Var_Trim',
           'Var_ToArray',
           'Var_Regex_sub',
           'Var_UpperCase',
          ]

dToggle: dict = {'0': '1',
                 '1': '0',
                 '': '1',
                 'true': 'false',
                 'false': 'true',
                 'on': 'off',
                 'off': 'on'}

def Var_Invert(uVarName:str) -> str:
    """
    Inverts a given variable value.
    Converts the following values
    [0|1]
    [false:true] [False:True] [FALSE:TRUE]
    [off:on][Off:On][OFF:ON]
    The changed variable value will be returned and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """

    uValue:str = GetVar(uVarName=uVarName)
    uValueOrg:str = uValue

    if uValue is not None:
        uResult:str = dToggle.get(uValue.lower())
        if uResult is not None:
            if uValue.isupper():            # TRUE, OFF
                uValue = uResult.upper()
            elif uValue[:1].isupper():      # True, Off
                uValue = uResult.capitalize()
            else:                           # true, off, 0, 1
                uValue = uResult
        # else: unknown value, keep uValue unchanged

    Logger.debug(f'Var_Invert: [{uValueOrg}] returned [{uValue}] (stored in {uVarName})')
    SetVar(uVarName=uVarName, oVarValue=uValue)
    return uValue

def Var_NormalizeInt(uVar:str) -> str:
    """
    Internal function to remove ".0" from a converted integer based string

    :param str uVar: The variable value for the action
    :return: The changed variable value
    """

    if uVar[-2:] == '.0':
        return uVar[:-2]
    else:
        return uVar


def Var_Increase(uVarName:str, uStep:str='1', uMax:str='') -> str:
    """
    Increase a given variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uStep:    The value to added to the original value, can be a variable itself
    :param str uMax:     The maximum value, which can't be exceeded, can be a variable itself, If empty, no limit is used
    :return: The changed variable value
    """

    try:
        uValue:str    = GetVar(uVarName=uVarName)
        uValueOrg:str = uValue

        if uValue == '':
            uValue = '0'
        uStepToUse:str = GetVar(uVarName=uStep)
        if uStepToUse == '':
            uStepToUse = uStep
        uStepToUse = ReplaceVars(uStepToUse)
        uMaxToUse:str = GetVar(uVarName=uMax)
        if uMaxToUse == '':
            uMaxToUse = uMax

        fValue:float = ToFloat(uValue)
        fValue += ToFloat(uStepToUse)
        if not uMaxToUse == '':
            fMaxToUse = ToFloat(uMaxToUse)
            if fValue > fMaxToUse:
                fValue = fMaxToUse
        uValue = ToUnicode(fValue)
        uValue = Var_NormalizeInt(uValue)
        Logger.debug(f'Var_Increase: [{uValueOrg}] plus [{uStepToUse}] returned [{uValue}]  (stored in [{uVarName}])')
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Increase: Invalid Argument', oException=e)
        return 'Error'

def Var_Decrease(uVarName:str, uStep:str, uMin:str) -> str:
    """
    Decrease a given variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uStep: The value to added to the original value, can be a variable itself
    :param str uMin: The minimum value, which can't be deceeded, can be a variable itself, If empty, no limit is used
    :return: The changed variable value
    """

    try:
        uValue:str      = GetVar(uVarName=uVarName)
        uValueOrg:str   = uValue
        if uValue == '':
            uValue = '0'

        uStepToUse:str = GetVar(uVarName=uStep)
        if uStepToUse == '':
            uStepToUse = uStep
        uMinToUse:str = GetVar(uVarName=uMin)
        uMinToUse = ReplaceVars(uMinToUse)
        if uMinToUse == '':
            uMinToUse = uMin

        fValue:float = ToFloat(uValue)
        fValue -= ToFloat(uStepToUse)
        if not uMinToUse == '':
            fMinToUse = ToFloat(uMinToUse)
            if fValue < fMinToUse:
                fValue = fMinToUse
        uValue = ToUnicode(fValue)
        uValue = Var_NormalizeInt(uValue)
        Logger.debug(f'Var_Decrease: [{uValueOrg}] minus [{uStepToUse}] returned [{uValue}]  (stored in [{uVarName}])')
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Decrease: Invalid Argument', oException=e)
        return 'Error'


def Var_Multiply(uVarName:str, uFactor:str) ->str:
    """
    Multiplies a given variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFactor: The value to multiply with the original value, can be a variable itself
    :return: The changed variable value
    """

    try:
        uValue:str    = GetVar(uVarName=uVarName)
        uValueOrg:str = uValue

        if uValue == '':
            return ''

        uFactorToUse:str = GetVar(uVarName=uFactor)
        if uFactorToUse == '':
            uFactorToUse = uFactor
        uFactorToUse = ReplaceVars(uFactorToUse)
        fFactor:float = ToFloat(uFactorToUse)
        fValue:float = ToFloat(uValue)
        fValue = fValue * fFactor
        uValue = ToUnicode(fValue)
        uValue = Var_NormalizeInt(uValue)
        Logger.debug(f'Var_Multiply: [{uValueOrg}] * [{uFactorToUse}] returned [{uValue}]  (stored in [{uVarName}])')
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Multiply: Invalid Argument', oException=e)
        return 'Error'


def Var_Divide(uVarName:str, uDivisor:str) -> str:
    """
    Divides a given variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uDivisor: The value to divide the original value with, can be a variable itself
    :return: The changed variable value
    """

    try:
        uValue:str      = GetVar(uVarName=uVarName)
        uValueOrg:str   = uValue
        if uValue == '':
            return ''

        uDivisorToUse:str = GetVar(uVarName=uDivisor)
        if uDivisorToUse == '':
            uDivisorToUse = uDivisor
        uDivisorToUse = ReplaceVars(uDivisorToUse)
        fDivisor:float = ToFloat(uDivisorToUse)

        if fDivisor == 0:
            return uValue

        fValue:float = ToFloat(uValue)
        fValue = fValue / fDivisor
        uValue = ToUnicode(fValue)
        uValue = Var_NormalizeInt(uValue)
        Logger.debug(f'Var_Divide: [{uValueOrg}] / [{uDivisorToUse}] returned [{uValue}]  (stored in [{uVarName}])')
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Divide: Invalid Argument', oException=e)
        return 'Error'

def Var_Power(uVarName:str, uPower:str) -> str:
    """
    Exponentiate a given variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uPower: The value to exponentiate the original value with, can be a variable itself
    :return: The changed variable value
    """

    try:
        uValue:str = GetVar(uVarName=uVarName)
        uValueOrg:str = uValue
        if uValue == '':
            return ''

        uPowerToUse:str = GetVar(uVarName=uPower)
        if uPowerToUse == '':
            uPowerToUse = uPower
        uPowerToUse = ReplaceVars(uPowerToUse)
        fPower:float = ToFloat(uPowerToUse)
        fValue:float = ToFloat(uValue)
        fValue = fValue ** fPower
        uValue = ToUnicode(fValue)
        uValue = Var_NormalizeInt(uValue)
        Logger.debug(f'Var_Power: [{uValueOrg}] ^ [{uPowerToUse}] returned [{uValue}]  (stored in [{uVarName}])')
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Power: Invalid Argument', oException=e)
        return 'Error'

def Var_UpperCase(uVarName:str) -> str:
    """
    Converts a variable value to uppercase.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """

    uValue:str = GetVar(uVarName=uVarName).upper()
    SetVar(uVarName=uVarName, oVarValue=uValue)
    return uValue


def Var_LowerCase(uVarName:str) -> str:
    """
    Converts a variable value to lowercase.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param stri uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """

    uValue:str = GetVar(uVarName=uVarName).lower()
    SetVar(uVarName=uVarName, oVarValue=uValue)
    return uValue


def Var_Trim(uVarName:str) -> str:
    """
    Removes trailing a leading spaces from a var value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """

    uValue:str = GetVar(uVarName=uVarName).strip()
    SetVar(uVarName=uVarName, oVarValue=uValue)
    return uValue


def Var_FromVar(uVarName:str, uContext:str='') -> str:
    """
    Pulls the variable value from a variable value which represents a variable name
    eg varname1 = "test"
    varname2 = "varname1"
    FromVar(varname2) returns "test"

    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the variable, from where the value is pulled
    :param str uContext: The context for the variable. Internally the context will be added as a prefix to the variable name
    :return: The changed variable value
    """

    uValue:str  = ReplaceVars(GetVar(uVarName=uVarName, uContext=uContext))
    uValue2:str = ReplaceVars(GetVar(uVarName=uValue,uContext=uContext))
    if uValue2 != '':
        uValue = uValue2
    else:
        # if not ExistVar(uVarName=uValue):
        if not ExistVar(uVarName=uVarName):
            Logger.warning(f"Warning: Fromvar for wrong value Varname={uVarName}, Value from Varname={uValue}, Value from Value={uValue2}" )
        # uValue=''
    SetVar(uVarName=uVarName, oVarValue=uValue,uContext=uContext)
    return uValue


def Var_ToVar(uVarName:str, uNewVarName:str) -> str:
    """
    Sets a variable value to a var name without variable translation
    eg varname1 = "test"
    varname2 = "varname1"
    ToVar('varname2','varname1') returns 'varname1'

    uNewVarName will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uNewVarName: The new variable value
    :return: uNewVarName
    """

    SetVarWithOutVarTranslation(uNewVarName, uVarName, "")
    return uNewVarName


def Var_Round(uVarName:str, uPos:str) -> str:
    """
    Rounds a var value to the given round position.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)
    Example: Round(1.81,0) return 2. Round(1.81,1) returns 1.80

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uPos: The round position
    :return: The changed variable value
    """

    uValue: str = GetVar(uVarName=uVarName)

    try:
        if uValue == '':
            return ''

        uPosToUse:str = GetVar(uVarName=uPos)
        if uPosToUse == '':
            uPosToUse = uPos
        iPos:int = int(uPosToUse)
        uValue = ToUnicode(Round(ToFloat(uValue), iPos))
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue

    except Exception as e:
        LogError(uMsg='Var_Round: Invalid Argument [' + uVarName + '=' + uValue + ']:', oException=e)
        return 'Error'


def Var_Concatenate(uVarName:str, uAddVar:str) -> str:
    """
    Adds a string to a variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uAddVar: The string to add to the var value, can be a variable itself
    :return: The changed variable value
    """

    uValue:str = GetVar(uVarName=uVarName)
    uValueAdd:str = GetVar(uVarName=uAddVar)
    if uValueAdd == '':
        uValueAdd = uAddVar
    uValue += uValueAdd
    SetVar(uVarName=uVarName, oVarValue=uValue)
    return uValue


def Var_Part(uVarName:str, uStart:str, uEnd:str) -> str:
    """
    Extracts a part of a variable value.
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uStart: The start position within the var value
    :param str uEnd: The end position within the var value
    :return: The changed variable value
    """

    try:
        uValue:str = GetVar(uVarName=uVarName)
        if uValue == '':
            return ''
        if not uStart == '':
            if not uEnd == '':
                uValue = uValue[int(uStart):int(uEnd)]
            else:
                uValue = uValue[int(uStart):]
        else:
            uValue = uValue[:int(uEnd)]
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Part: Invalid Argument', oException=e)
        return 'Error'

def Var_Len(uVarName: str, uDestVar:str) -> str:
    """
    Returns the length of a variable value.
    The changed variable value will be returned and stored in the destination var (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uDestVar: The destination var for the var value length
    :return: The length of the variable value
    """

    uValue = GetVar(uVarName=uVarName)
    uValue = ToUnicode(len(uValue))
    SetVar(uVarName=uDestVar, oVarValue=uValue)
    return uValue


def Var_StringToHexString(uVarName:str) -> str:
    """
    Converts a var value to a hex string.
    The changed variable value will be returned and stored in the destination var (Triggers raised if set)
    eg: "paul" to "7061756c"

    :param str uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """
    uValue = GetVar(uVarName=uVarName)
    try:
        uValue = ToUnicode(uValue.encode('utf-8').hex())
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_StringToHexString: Invalid Argument [' + uVarName + '=' + uValue + ']:', oException=e)
        return 'Error'


def Var_HexStringToString(uVarName:str) -> str:
    """
    Converts a var value which represents a hex string to a string which represents the ASCII.
    The changed variable value will be returned and stored in the destination var (Triggers raised if set)
    eg: "7061756c" to "paul"

    :param str uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """
    uValue: str = GetVar(uVarName=uVarName)
    try:
        uValue=ToUnicode(bytearray.fromhex(uValue).decode())
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_HexStringToString: Invalid Argument [' + uVarName + '=' + uValue + ']:', oException=e)
        return 'Error'


def Var_Find(uVarName:str, uFindVar:str, uDestVar:str) -> str:
    """
    Finds the posiion of a substring in a variable value.
    The changed variable value will be returned and stored in the destination var (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFindVar: The string to search for
    :param str uDestVar: The name of the variable for the result (the Position) If not found, '-1' will be returned
    :return: The position of the substring
    """

    uValue:str = GetVar(uVarName=uVarName)
    if uValue == '':
        uValue = uVarName
    uValue = ReplaceVars(uValue)

    uFindVar = ReplaceVars(uFindVar)
    iPos:int = uValue.find(uFindVar)
    uResult:str = ToUnicode(iPos)
    SetVar(uVarName=uDestVar, oVarValue=uResult)
    if len(uFindVar)<100 and len(uResult)<100:
        Logger.debug(f'Var_Find: [{uFindVar}] in [{uValue}] returned [{uResult}]  (stored in [{uDestVar}])')
    else:
        Logger.debug(f'Var_Find: [{uFindVar[:50]}...] in [{uValue[:50]}...] returned [{uResult}]  (stored in [{uDestVar}])')
    return uResult


def _ArraySortKey(uVarName:str) -> List[Union[str,int]]:
    """
    Sort key for array vars: numeric indices are compared as numbers, so [9] is sorted before [10]

    :param str uVarName: The full variable name, including the indices
    :return: A list of the name parts, where the numeric indices are integers
    """

    aParts:List[Union[str,int]] = re.split(r'\[(\d+)\]', uVarName)
    i:int
    # every second part is a numeric index
    for i in range(1, len(aParts), 2):
        aParts[i] = int(aParts[i])
    return aParts

def _ArrayExSortKey(tItem:Tuple[str,str]) -> List[Union[str,int]]:
    """
    Same as _ArraySortKey, but for the tuples of Var_GetArrayEx

    :param tuple tItem: A tuple (varname, varindex)
    :return: The sort key of the varname
    """

    return _ArraySortKey(tItem[0])

def Var_GetArray(uVarName:str, iLevel:int, bSort:bool = True) -> List[str]:
    """
    Returns an array of vars from the uservars, if the VarName is indexed

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param int iLevel: The array level, which means the nested level of square brackets '[xx]'
    :param bool bSort: Flag, if the array should be sorted
    :return: An array of vars for the selected level
    """

    aRet:List[str] = []
    iPosStart:int = Find_nth_Character(uVarName, "[", iLevel)
    if iPosStart > 0:
        uRootVarName:str = uVarName[:iPosStart + 1]
        uTail = uVarName[uVarName.rfind(']')+1:]
        for uName in ORCA.vars.Globals.dUserVars:
            if uName.startswith(uRootVarName) and len(uName)>len(uRootVarName) and uName[len(uRootVarName)]!=']':
                if uTail == '':
                    aRet.append(uName)
                else:
                    uRemains = uName[uName.find(']',iPosStart+1)+1:]
                    if uRemains.startswith(uTail):
                        aRet.append(uName)

        if bSort:
            aRet = sorted(aRet, key=_ArraySortKey)
    return aRet

def Var_GetArrayEx(uVarName:str, iLevel:int, bSort:bool = True) -> List[Tuple[str,str]]:
    """
    Returns an array of Tuple vars from the uservars, if the VarName is indexed

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param int iLevel: The array level, which means the nested level of square brackets '[xx]'
    :param bool bSort: Flag, if the array should be sorted
    :return: An array of tupleds (varname, varindex) for the selected level, where index is the varindex in the brackets
    """

    aRet:List[Tuple[str,str]] = []
    iPosStart:int = Find_nth_Character(uVarName, '[', iLevel)
    if iPosStart > 0:
        uRootVarName:str = uVarName[:iPosStart + 1]
        for uName in ORCA.vars.Globals.dUserVars:
            if isinstance(uName,str):
                if uName.startswith(uRootVarName) and len(uName)>len(uRootVarName) and uName[len(uRootVarName)]!=']':
                    uIndex=uName[iPosStart+1:uName.find(']',iPosStart+1)]
                    aRet.append((uName,uIndex))
        if bSort:
            aRet = sorted(aRet, key=_ArrayExSortKey)
    return aRet


def Var_DelArray(uVarName:str) -> None:
    """
    Deletes a var array, the var name needs to end with []. No Triggers will be raised

    :param str uVarName: The array name
    """

    uKeyName:str = uVarName[:-1]
    aDelKeys:List[str] = []
    for uKey, uValue in ORCA.vars.Globals.dUserVars.items():
        if uKey.startswith(uKeyName):
            aDelKeys.append(uKey)
    for uKey in aDelKeys:
        del ORCA.vars.Globals.dUserVars[uKey]

def Var_ToArray(uVarName:str, uSeparator:str) -> List[str]:
    """
    Returns an array of vars from a variable holding a list of values

    eg:
    myvar="5,7,1"
    This converts to myvar[0]=5, myvar[1]=7, myvar[2] = 1

    :param str uVarName: The variable name which for a list of value, from where the value is pulled
    :param int uSeparator: The separating character, default is ','
    """

    aRet:List[str] = []
    uValue:str
    i:int
    if uSeparator=='':
        uSeparator=','
    try:
        uValue=GetVar(uVarName=uVarName)
        if uValue.startswith('[') and  uValue.count('[')==1  and  uValue.count(uSeparator)>0:
            uValue=uValue[1:]
        if uValue.endswith(']')  and  uValue.count(']')==1  and  uValue.count(uSeparator)>0:
            uValue=uValue[:-1]

        aRet=uValue.split(uSeparator)
        Var_DelArray(uVarName=f'{uVarName}[]')
        for i in range(len(aRet)):
            Logger.debug(f'Var_ToArray: Result [{uVarName}[{i}]]=[{aRet[i]}]')
            SetVar(uVarName=f'{uVarName}[{i}]',oVarValue=aRet[i])
        return aRet
    except Exception as e:
        LogError(uMsg=f'Var_ToArray: Invalid Argument [{uVarName}]', oException=e)
        return []

def Var_Hex2Int(uVarName:str) -> str:
    """
    Converts a Variable which represents an hex value to a string of an Int value
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :return: The changed variable value
    """

    uValue: str = GetVar(uVarName=uVarName)
    try:
        if uValue == '':
            return '0'
        if uValue == 'Error':
            return '0'

        if uValue.lower().startswith('0x'):
            iValue = int(uValue, 0)
        else:
            iValue = int(uValue, 16)

        uValue = ToUnicode(iValue)
        uValue = Var_NormalizeInt(uValue)
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg=f'Var_Hex2Int: Invalid Argument ({uValue}):', oException=e)
        return '0'


def Var_Int2Hex(uVarName:str, uFormat:str='{0:0>2X}') -> str:
    """
    Converts a Variable which represents an int value to a string of a hex value
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFormat: The format to use for the conversion
    :return: The changed variable value
    """

    uValue: str = GetVar(uVarName=uVarName)
    try:

        if uValue == '':
            return '0'
        if uValue == 'Error':
            return '0'

        uValue = uFormat.format(int(uValue))
        uValue = ToUnicode(uValue)
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg=f'Var_Int2Hex: Invalid Argument ({uValue}):', oException=e)
        return '0'


def Var_Regex_sub(uVarName:str, uFormat:str='', uReplace='') -> str:
    """
    Applies an regex substitute command to a var
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFormat: The regex string to apply
    :param str uReplace: The replacement string
    :return: The changed variable value
    """

    uValue_Tmp:str
    uValue: str = GetVar(uVarName=uVarName)
    try:

        if uValue == '':
            return '0'
        if uValue == 'Error':
            return '0'

        uValue_Tmp = re.sub(uFormat, uReplace, uValue)
        uValue = ToUnicode(uValue_Tmp)
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg=f'Var_Regex_sub: Invalid Argument ({uValue}):', oException=e)
        return '0'

def Var_LoadFile(uVarName:str, uFileName:str) -> str:
    """
    Loads the content a file into a var
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFileName: The filename for the content to load
    :return: The changed variable value
    """

    try:
        oFileName:cFileName = cFileName(uFileName)
        uValue:str = oFileName.Load()
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg=f'Var_LoadFile: Error Loading File Content ({uVarName}:{uFileName})', oException=e)
        return ''


def Var_Format(uVarName:str, uFormat:str):
    """
    Formats a variable content to a given format
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFormat: The format to use (python syntax)
    :return: The changed variable value
    """

    try:
        uValue:str = GetVar(uVarName=uVarName)
        if uValue is None:
            return ''
        uFormatToUse:str = ORCA.vars.Globals.dUserVars.get(uFormat)
        if uFormatToUse is None:
            uFormatToUse = uFormat

        if uFormatToUse.startswith('(int)'):
            uFormatToUse = uFormatToUse[5:]
            uValue = uFormatToUse.format(int(ToFloat(uValue)))
        elif uFormatToUse.startswith('(float)'):
            uFormatToUse = uFormatToUse[7:]
            uValue = uFormatToUse.format(ToFloat(uValue))
        elif uFormatToUse.startswith('(hms)'):
            # value in seconds, the format gets: {0} total hours, {1} minutes, {2} seconds, {3} days, {4} hours of the day (0-23)
            uFormatToUse = uFormatToUse[5:]
            iSeconds:int = int(ToFloat(uValue))
            uValue = uFormatToUse.format(iSeconds // 3600, (iSeconds % 3600) // 60, iSeconds % 60, iSeconds // 86400, (iSeconds % 86400) // 3600)
        SetVar(uVarName=uVarName, oVarValue=uValue)
        return uValue
    except Exception as e:
        LogError(uMsg='Var_Format: Invalid Argument', oException=e)
        return ''

def Var_StringToTime(uVarName:str, uFormat:str, uGap:str):
    """
    Converts a time string into a language local time string
    The changed variable value will be return and stored in the user vars (Triggers raised if set)

    :param str uVarName: The variable name for the action, from where the value is pulled
    :param str uFormat: The format to use (python datetime.strptime syntax).  You might add the requested output to the format at the beginning of the string: #D #T #DT, If not given, date and time will returned. eg: #D%Y-%m-%dT%H:%M:%SZ will just return the date
    :param str uGap: The time delta to add (in milliseconnds if no time given,
    :return: The changed variable value
    """


    bUseDate:bool = False
    bUseTime:bool = False
    uValue:str
    uFormatToUse:str
    uResult:str = ''
    oDateTime:datetime
    iGap:int

    try:
        uValue = GetVar(uVarName=uVarName)
        if uValue is None:
            return ''
        uFormatToUse:str = ORCA.vars.Globals.dUserVars.get(uFormat)
        if uFormatToUse is None:
            uFormatToUse = uFormat

        if uFormatToUse.startswith('#'):
            if uFormatToUse.startswith('#DT') or uFormatToUse.startswith('#TD'):
                bUseDate = True
                bUseTime = True
                uFormatToUse = uFormatToUse[3:]
            elif uFormatToUse.startswith('#D'):
                bUseDate = True
                uFormatToUse = uFormatToUse[2:]
            elif uFormatToUse.startswith('#T'):
                bUseTime = True
                uFormatToUse = uFormatToUse[2:]
        else:
            bUseDate = True
            bUseTime = True
        oDateTime = datetime.strptime(uValue,uFormatToUse)
        if uGap:
            iGap=ToInt(uGap)
            oDateTime = oDateTime + timedelta(milliseconds=iGap)

        if bUseDate:
            uResult=Globals.oLanguage.GetLocalizedDate(Globals.bLongDate, Globals.bLongMonth, Globals.bLongDay,oDateTime.timetuple())
            if bUseTime:
                uResult = uResult+' '
        if bUseTime:
            uResult = uResult+Globals.oLanguage.GetLocalizedTime(Globals.bClockWithSeconds,oDateTime.timetuple())+' '
        SetVar(uVarName=uVarName, oVarValue=uResult)
        return uResult
    except Exception as e:
        LogError(uMsg='Var_StringToTime: Invalid Argument', oException=e)
        return ''
