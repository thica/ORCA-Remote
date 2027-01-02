# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
import re

from kivy.logger                import Logger
from ORCA.utils.LogError        import LogError
from ORCA.utils.typeconvert     import ToUnicode
from ORCA.Globals import Globals
import ORCA.vars.Globals

__all__ = ['ReplaceDefVars',
           'ReplaceVars'
          ]

rPatternVar     = r"\$var\(([\w\s\[\]\-\+_]+)\)"
rPatternLVar    = r"\$lvar\(([\w\s\[\]\-\+_]+)\)"
rPatternCVar    = r"\$cvar\(([\w\s\[\]\-\+_]+)\)"
rPatternDefVar  = r"\$dvar\(([\w\s\[\]\-\+_]+)\)"



def _VarDefReplace(oMatch) -> str:
    """
    Internal Helper function used by the regex function to parse the definition variable name and returns its value

    :param re.Match Object oMatch: The regex match pattern
    :return: The definition var with the given var name
    """

    uNumber:str = oMatch.string[oMatch.regs[1][0]:oMatch.regs[1][1]]
    uReturn:str = ORCA.vars.Globals.dDefVars.get(uNumber)
    if uReturn is None:
        uReturn = oMatch.string[oMatch.regs[0][0]:oMatch.regs[0][1]]
        Logger.error(f'Vars: ReplaceDefVars: Var not found: [{uNumber}] in [{ToUnicode(oMatch.string)}]')  # DumpDefinitionVars(this.dDefVars)
    uReturn = str(uReturn)
    return uReturn


def _VarReplace(oMatch) -> str:
    """
    Internal Helper function used by the regex function to parse the user variable name and returns its value

    :param re.Match Object oMatch: The regex match pattern
    :return: The user var with the given var name
    """

    uNumber:str = oMatch.string[oMatch.regs[1][0]:oMatch.regs[1][1]]
    uReturn:str = ORCA.vars.Globals.dUserVars.get(uNumber)
    if uReturn is None:
        uReturn = oMatch.string[oMatch.regs[0][0]:oMatch.regs[0][1]]
        Logger.warning('Vars: ReplaceVars: Var not found:' + uNumber)
    return uReturn


def _LanguageVarReplace(oMatch) -> str:
    """
    Internal Helper function used by the regex function to parse the language variable name and returns its value

    :param re.Match Object oMatch: The regex match pattern
    :return: The language var with the given var name
    """

    uNumber = oMatch.string[oMatch.regs[1][0]:oMatch.regs[1][1]]
    return Globals.oLanguage.StringIDToString(uNumber)

def _ContextVarReplace(oMatch) -> str:
    """
    Internal Helper function used by the regex function to parse the variable name for a specific context and returns its value

    :param re.Match Object oMatch: The regex match pattern
    :return: The user var with the given var name in the context, or an empty string, if the var does not exist
    """
    uNumber:str = oMatch.string[oMatch.regs[1][0]:oMatch.regs[1][1]]
    uReturn:str = ORCA.vars.Globals.dUserVars.get(ORCA.vars.Globals.uRepContext + uNumber)
    if uReturn is None:
        # by purpose not the placeholder: conditions like $cvar(NAME)== need to detect missing vars as empty
        uReturn = ''
        Logger.debug('Vars: ReplaceVars: Context var not found:' + uNumber)
    return uReturn


def ReplaceDefVars(uOrgIn:str, dArray:Dict[str,str]) -> str:
    """
    Replaces all occurences of $dvar(xxx) with the definition vars, with name xxx.
    Multiple var placeholder can be given in on string in any combination.
    Nested var placeholder "$dvar($dvar(xxx)) are not allowed.
    A warning will be given if the variable name xxx does not exist

    :param str uOrgIn: The string, where the variable placeholer should be replaced
    :param dict dArray: A dict of definition vars, which should be used for the replacement
    :return: The string with replaced variables or the orginal string, if not variables are defined
    """

    ORCA.vars.Globals.dDefVars = dArray
    return re.sub(rPatternDefVar, _VarDefReplace, uOrgIn)


def ReplaceVars(uOrgIn:str, uContext:str='') -> str:
    """
    Replaces all occurences of $var(xxx) and $lvar(lll) with the uservars or language vars, with name xxx/lll.
    If a context is given, $cvar(ccc) will be replaced as well with the uservar ccc of the context (empty, if it does not exist).
    Multiple var placeholder can be given in on string in any combination.
    Nested var placeholder "$var($var(xxx)) are not allowed.
    A warning will be given if the variable name does not exist

    :param str uOrgIn: The string, where the variable placeholer should be replaced
    :param str uContext: The context for the var, default empty. This should be the same context as given in SetVar
    :return: The string with replaced variables or the orginal string, if not variables are defined
    """
    uTmp:str = ''

    if uOrgIn is None:
        return ''

    try:
        uTmp = re.sub(rPatternVar, _VarReplace, uOrgIn)
        uTmp = re.sub(rPatternLVar, _LanguageVarReplace, uTmp)
        if uContext != '':
            ORCA.vars.Globals.uRepContext = uContext
            uTmp = re.sub(rPatternCVar, _ContextVarReplace, uTmp)

    except Exception as e:
        if '$var(' in uOrgIn or '$lvar(' in uOrgIn:
            LogError(uMsg=f'Vars: ReplaceVars: Runtime Error: {ToUnicode(uOrgIn)} ', oException=e)
        else:
            uTmp = uOrgIn

    return uTmp
