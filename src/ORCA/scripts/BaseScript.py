# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations
from typing     import Union
from typing     import Dict
from abc        import ABC
from abc        import abstractmethod

from ORCA.settings.BaseObject           import cBaseObject
from ORCA.scripts.ScriptConfig          import cScriptConfig
from ORCA.scripts.BaseScriptSettings    import cBaseScriptSettings
from ORCA.utils.FileName                import cFileName
from ORCA.utils.ParseResult             import cResultParser
from ORCA.Globals                       import Globals

class cScriptResultParser(cResultParser):
    """ Resultparser object for Scripts  """
    def __init__(self,oScript:cBaseScript):
        super().__init__()
        self.oScript:cBaseScript  = oScript
        self.uObjectName:str      = oScript.uObjectName
        self.uDebugContext        = f'Script {self.uObjectName} '
        self.uContext             = self.uObjectName

class cBaseScript(cBaseObject,ABC):
    """ basic script class to inherit all scripts from """

    class cScriptSettings(cBaseScriptSettings):
        """ Needs to be implemented by main script class """
        pass

    def __init__(self):

        """
        sortorder

        auto                = unspecified
        first               = begin of list in type
        last                = end of list in type
        before:scriptname   = before given script name
        after:scriptname   = after given script name

        on Logical conficts result is unspecified

        """

        super().__init__()

        # self.oFnConfig                            = None
        self.uConfigName                            = 'SCRIPTDEFAULT'
        self.uObjectType                            = 'script'
        self.uIniFileLocation                       = 'global'
        self.uObjectName                            = 'Script'

        self.uSection:str                           = ''
        self.uSortOrder:str                         = 'auto'
        self.uSubType:str                           = 'Generic'
        self.uType:str                              = 'Generic'
        self.oResultParser:cScriptResultParser      = cScriptResultParser(self)
        self.bNeedsPause:bool                       = False
        self.bNeedsResume:bool                      = False
        self.bNeedsRestore:bool                     = False
        self.bNeedsDeInit:bool                      = False
        self.bIsUsed:bool                           = False

    def Init(self,uObjectName:str,oFnObject:Union[cFileName,None]=None) -> None:
        """ Initializes the script """
        super().Init(uObjectName,oFnObject)
        self.oObjectConfig        = cScriptConfig(self)
        self.oObjectConfig.Init()

    @abstractmethod
    def RunScript(self, *args, **kwargs) -> Union[Dict,None]:
        """ Dummy """
        self.bIsUsed = True
        return {}

    # noinspection PyMethodMayBeStatic
    def ShowSettings(self) -> None:
        """  shows the settings dialog """
        Globals.oTheScreen.AddActionToQueue(aActions=[{'string':'updatewidget','widgetname':'Scriptsettings'}])

    def GetNewSettingObject(self) -> cBaseScriptSettings:
        return self.cScriptSettings(self)

    @classmethod
    def GetConfigJSONforParameters(cls,dDefaults) -> Dict[str,Dict]:
        """ Base class """
        return {}

    def OnPause(self, uSettingName:str, bForce:bool=False) -> None:
        self.ShowInfo(uMsg=f'Script {self.uObjectName} OnPause for {uSettingName}')

    def OnResume(self, uSettingName:str, bForce:bool=False) -> None:
        self.ShowInfo(uMsg=f'Script {self.uObjectName} OnResume for {uSettingName}')

    def OnRestore(self, uSettingName:str, bForce:bool=False) -> None:
        self.ShowInfo(uMsg=f'Script {self.uObjectName} OnRestore for {uSettingName}')


