# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                             import annotations
from typing                                 import TYPE_CHECKING
from typing                                 import Dict
from typing                                 import List
from typing                                 import Union
from typing                                 import Any
from typing                                 import Optional
from xml.etree.ElementTree                  import Element
from kivy.logger                            import Logger
from ORCA.utils.LogError                    import LogError
from ORCA.utils.typeconvert                 import ToIntVersion
from ORCA.utils.typeconvert                 import ToUnicode
from ORCA.utils.typeconvert                 import ToInt
from ORCA.utils.FileName                    import cFileName
from ORCA.utils.Path                        import cPath
from ORCA.vars.Access                       import SetVar
from ORCA.download.RepManagerEntry          import cRepManagerEntry
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.utils.XML                         import Orca_FromString
from ORCA.utils.CachedFile                  import CachedFile
from ORCA.Globals                           import Globals

__all__ = ['cBaseObject','cBaseObjects']

if TYPE_CHECKING:
    from ORCA.settings.BaseSettings import cBaseSettings
    from ORCA.settings.BaseConfig import cBaseConfig

"""
Base Module for Scripts and Interfaces
"""


class cBaseObject:
    """
    Base Class for Interfaces AND Scripts
    Mainly to provide common functionality for settings, logging , pause / resume
    """

    def __init__(self):
        self.dSettings:Dict[str,cBaseSettings]  = {}
        self.bIsInit:bool                       = False
        self.iMyVersion:int                     = ToIntVersion('1.0.0')
        self.iOrcaVersion:int                   = ToIntVersion('1.0.0')     #OrcaVersion defines for what Orca Version the Interface has been developed
        self.oFnObject:Optional[cFileName]      = None
        self.oObjectConfig:cBaseConfig          = None
        self.oPathMyData:Optional[cPath]        = None
        self.oPathMyCode:Optional[cPath]        = None
        self.uConfigName:str                    = 'DEFAULT'
        self.uIniFileLocation:str               = 'local'
        self.uObjectName:str                    = ''
        self.uObjectType:str                    = ''
        self.oFnAction:Optional[cFileName]      = None
        self.bActionsLoaded:bool                = False

    def Init(self,uObjectName:str,oFnObject:Optional[cFileName]=None) -> None:
        """ Initializes the object """

        self.bIsInit            = True
        self.uObjectName        = uObjectName

        if self.uObjectType == 'script':
            self.oPathMyCode = Globals.oScripts.dScriptPathList[self.uObjectName]
            if self.uIniFileLocation == 'global':
                self.oPathMyData = Globals.oPathGlobalSettingsScripts + self.uObjectName
            elif self.uIniFileLocation == 'local':
                self.oPathMyData = Globals.oDefinitionPathes.oPathDefinitionScriptSettings +self.uObjectName
        else:
            self.oPathMyCode = Globals.oPathInterface + self.uObjectName
            if self.uIniFileLocation == 'global':
                self.oPathMyData = Globals.oPathGlobalSettingsInterfaces + self.uObjectName
            elif self.uIniFileLocation == 'local':
                self.oPathMyData = Globals.oDefinitionPathes.oPathDefinitionInterfaceSettings +self.uObjectName

        if self.oPathMyData is not None:
            if not self.oPathMyData.Exists():
                self.oPathMyData.Create()

        self.oFnObject            = cFileName(oFnObject)
        self.oFnAction            = cFileName(self.oPathMyCode+'actions')+'customactions.xml'

        Globals.oLanguage.LoadXmlFile(self.uObjectType.upper(), self.uObjectName)
        oRepManagerEntry:cRepManagerEntry = cRepManagerEntry(oFileName=oFnObject)
        if oRepManagerEntry.ParseFromSourceFile():
            self.iMyVersion     = oRepManagerEntry.oRepEntry.iVersion
            self.iOrcaVersion   = oRepManagerEntry.oRepEntry.iMinOrcaVersion
        self.LoadActions()

    def DeInit(self, **kwargs) -> None:
        pass

    def OnPause(self,**kwargs) -> None:
        """ called by system, if the device goes on pause """
        pass
    def OnResume(self,**kwargs) -> None:
        """ called by system, if the device resumes """
        pass
    def _FormatShowMessage(self,*,uMsg:str,uParConfigName:str='',uParAdd:str='') -> str:
        """
        Creates a debug line for the object

        :param str uMsg: The message to show
        :param str uParConfigName:  The name of the configuration
        :return: The formatted debug string
        """
        uConfigName:str = ''
        if uParConfigName:
            uConfigName = '/' + uParConfigName
        if uParAdd!='':
            uConfigName = uConfigName+'/' + uConfigName

        return f'{self.uObjectType.capitalize()} {self.uObjectName}-{uConfigName}: {uMsg}'

    def ShowWarning(self,*,uMsg:str,uParConfigName:str='') -> str:
        """
        Writes a warning message

        :param str uMsg: The warning message
        :param str uParConfigName: The configuration name
        :return: The written logfile entry
        """
        uRet:str = self._FormatShowMessage(uMsg=uMsg,uParConfigName=uParConfigName)
        Logger.warning (uRet)
        return uRet

    def ShowDebug(self,*,uMsg:str,uParConfigName:str='') -> str:
        """
        writes a debug message

        :rtype: str
        :param str uMsg: The debug message
        :param str uParConfigName: The configuration name
        :return: The written logfile entry
        """
        uRet:str = self._FormatShowMessage(uMsg=uMsg,uParConfigName=uParConfigName)
        Logger.debug (uRet)
        return uRet

    def ShowInfo(self,*,uMsg:str,uParConfigName:str='') -> str:
        """
        writes a info message

        :param str uMsg: The info message
        :param str uParConfigName: The configuration name
        :return: The written logfile entry
        """

        uRet:str = self._FormatShowMessage(uMsg=uMsg,uParConfigName=uParConfigName)
        Logger.info (uRet)
        return uRet

    def ShowError(self,*,uMsg:str, uParConfigName:str='',uParAdd:str='',oException:Exception=None) -> str:
        """
        writes an error message

        :param str uMsg: The error message
        :param str uParConfigName: The configuration name
        :param str uParAdd: The additional text
        :param exception oException: Optional, an exception to show
        :return: The written logfile entry
        """

        uRet:str = self._FormatShowMessage(uMsg=uMsg,uParConfigName=uParConfigName,uParAdd=uParAdd)
        iErrNo:int = 0
        if oException is not None:
            if hasattr(oException,'errno'):
                iErrNo = ToInt(oException.errno)
        if iErrNo is  None:
            iErrNo = 12345
        if iErrNo!=0:
            uRet = uRet + ' '+ToUnicode(iErrNo)
        uRet=LogError(uMsg=uRet,oException=oException)
        return uRet

    def GetConfigJSON(self) -> Dict:
        """
        Abstract function, needs to be overridden by object class

        :rtype: dict
        :return: Dummy function, returns empty dict
        """
        return {}

    def GetNewSettingObject(self) -> Union[cBaseSettings,None]:
        """ Dummy """
        return None


    def GetSettingObjectForConfigName(self,*,uConfigName:str) -> cBaseSettings:
        """
        Creates/returns a config object

        :param string uConfigName: The Name of the configuration
        :return: a Setting object
        """

        oSetting: cBaseSettings
        oSetting = self.dSettings.get(uConfigName)

        if oSetting is None:
            uConfigName = ReplaceVars(uConfigName)
            oSetting = self.dSettings.get(uConfigName)

        if oSetting is None:
            oSetting = self.GetNewSettingObject()
            self.dSettings[uConfigName]=oSetting
            oSetting.ReadConfigFromIniFile(uConfigName=uConfigName)
        return oSetting

    def CreateCodesetListJSONString(self) -> str:
        """ Dummy """
        pass

    def LoadActions(self) -> None:
        """ parses the script / interface specific actions """
        Logger.info (f'Loading Actions for {self.uObjectType}: {self.uObjectName}')
        if self.oFnAction.Exists():
            if not self.bActionsLoaded:
                uET_Data = CachedFile(oFileName=self.oFnAction)
                oET_Root:Element = Orca_FromString(uET_Data=uET_Data, oDef=None, uFileName=str(self.oFnAction))
                Globals.oActions.LoadActionsSub(oET_Root=oET_Root,uSegmentTag='actions',uListTag='action',dTargetDic=Globals.oActions.dActionsCommands,uFileName=str(self.oFnAction))
                self.bActionsLoaded = True
        else:
            Logger.debug (f'No Actions for {self.uObjectName}')


class cBaseObjects:
    """ A base class for interface and script container classes """

    def __init__(self,*,uType:str,uPrefix:str):
        self.aObjectNameList:List[str]                              = []        # list of all names of all scripts
        self.dObjects:Dict[str,cBaseObject]                         = {}
        self.aObjectNameList:List[str]                              = []        # list of all names of all objects (scripts/interfaces)
        self.uType:str                                              = uType     # For future extension, so that the base class knows it parent type
        self.uPrefix:str                                            = uPrefix   # Prefix for the var name of the list of all configs / sections
        self.dModules:Dict[str,Any]                                 = {}        # dict of all python modules for all objects (scripts/interfaces)

    def RegisterObjects(self,*,dObjects:Dict[str,cBaseObject]) -> None:
        """
        Registers the objects
        :param dObjects: The objects list as dict
        :return: None
        """
        self.dObjects=dObjects

    def CreateJsonSectionList(self,*,aObjectList:List[str]) -> str:
        """
        Creates a list of all sections of all given objects in a json format. Sets the var as well
        :param aObjectList: The list of objects, (list of names)
        :return:
        """

        oObject:cBaseObject
        uRetJson:str = '['
        uObjectName:str
        for uObjectName in aObjectList:
            oObject=self.dObjects[uObjectName]
            if len(oObject.oObjectConfig.aSections)==0:
                oObject.oObjectConfig.GetSectionList()
            uRetJson+='['+oObject.oObjectConfig.CreateSectionsJSONString()+'],'
        if uRetJson.endswith(','):
            uRetJson=uRetJson[:-1]+']'
        else:
            uRetJson=uRetJson+"]"
        SetVar(uVarName=self.uPrefix+'_'+'SETTINGSECTIONLIST', oVarValue=uRetJson)
        return uRetJson

    def OnPause(self, **kwargs) -> None:
        pass

    def OnResume(self, **kwargs) -> None:
        pass

    def DeInit(self, **kwargs) -> None:
        pass


    def Init(self) -> None:
        return

    def Clear(self) -> None:
        """
        Removes all loaded objects (eg on restart). The list of available objects (aObjectNameList) is kept.
        Each object is de-initialized and its notifications are removed.
        When loaded again, the objects are newly created (including their actions, language files and settings)
        """
        uObjectName:str
        oObject:cBaseObject
        for uObjectName, oObject in list(self.dObjects.items()):
            try:
                oObject.DeInit()
            except Exception as e:
                LogError(uMsg=f'Error on DeInit of {uObjectName}',oException=e)
            Globals.oNotifications.UnRegisterNotifications_ByOwner(oOwner=oObject)
        self.DeInit()
        self.dObjects.clear()
        self.dModules.clear()
