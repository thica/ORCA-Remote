# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.vars.Access import SetVar
from ORCA.definition.DefinitionPathes import cDefinitionPathes
from ORCA.Globals import Globals

__all__ = ['SetDefinitionPathes',
           'SetDefinitionContext',
           'RestoreDefinitionContext'
           ]

def SetDefinitionPathes(*,uDefinitionName:str, uDefinitionPathName:str='') -> None:
    """
    Sets the definition path's to a specific definition
    """
    if not uDefinitionName in Globals.dDefinitionPathes:
        oDefinitionPathes:cDefinitionPathes = cDefinitionPathes(uDefinitionName=uDefinitionName, uDefinitionPathName=uDefinitionPathName)
        Globals.dDefinitionPathes[uDefinitionName] = oDefinitionPathes

    Globals.oDefinitionPathes = Globals.dDefinitionPathes[uDefinitionName]

    SetVar(uVarName='DEFINITIONPATH',                  oVarValue=str(Globals.oDefinitionPathes.oPathDefinition))
    SetVar(uVarName='DEFINITIONFILENAME',              oVarValue=str(Globals.oDefinitionPathes.oFnDefinition))
    SetVar(uVarName='DEFINITIONNAME',                  oVarValue=Globals.uDefinitionName)
    SetVar(uVarName='DEFINITIONPATHSKINELEMENTS',      oVarValue=str(Globals.oDefinitionPathes.oPathDefinitionSkinElements))
    return None

def SetDefinitionContext(*,uDefinitionName:str, uDefinitionPathName:str='') -> None:
    """
    Changes the context (mainly the the definition pathes) to a specific definition
    """
    if Globals.uDefinitionContext != uDefinitionName:
        Globals.uDefinitionContext = uDefinitionName
        SetDefinitionPathes(uDefinitionName=uDefinitionName, uDefinitionPathName=uDefinitionPathName)
    return None

def RestoreDefinitionContext() -> None:
    """
    Restores the context (mainly the the definition pathes) to the main definition
    """
    SetDefinitionContext(uDefinitionName=Globals.uDefinitionName)
    return None
