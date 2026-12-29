# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                     import annotations
from typing                         import TYPE_CHECKING

from typing                         import List
from typing                         import Dict
from typing                         import Union
from typing                         import cast
from kivy.logger                    import Logger
from ORCA.ui.ShowErrorPopUp         import ShowErrorPopUp
from ORCA.utils.FileName            import cFileName
from ORCA.utils.LogError            import LogError
from ORCA.vars.Access               import SetVar
from ORCA.vars.Replace              import ReplaceVars
from ORCA.interfaces.BaseInterface  import cBaseInterFace
from ORCA.utils.ModuleLoader        import cModule
from ORCA.actions.ReturnCode        import eReturnCode
from ORCA.settings.BaseObject       import cBaseObjects
from xml.etree.ElementTree          import Element
from ORCA.utils.XML                 import Orca_FromString
from ORCA.Globals                   import Globals

if TYPE_CHECKING:
    from ORCA.interfaces.BaseInterfaceSettings import cBaseInterFaceSettings
    from ORCA.action.Action import cAction

class cInterFaces(cBaseObjects):
    """ A container class for all interfaces """
    def __init__(self):
        cBaseObjects.__init__(self,uType='INTERFACES',uPrefix='INTERFACES')
        #list of all Interfaces
        self.uInterFaceListSettingString:str        = ''
        self.dUsedInterfaces:Dict[str,bool]             = {}

    def DeInit(self) -> None:
        super().DeInit()
        self.dUsedInterfaces.clear()

    def InitVars(self) -> None:
        """ Clears the list of interfaces """
        self.dUsedInterfaces.clear()

    def LoadInterfaceList(self) -> None:
        """ loads the list of all interfaces """
        Logger.debug ('Interfaces: Loading Interface List')
        uInterFaceName:str
        self.uInterFaceListSettingString = ''
        self.aObjectNameList = Globals.oPathInterface.GetFolderList()
        self.aObjectNameList.sort(key = lambda x: x)

        for uInterFaceName in self.aObjectNameList:
            self.uInterFaceListSettingString+= f'"{uInterFaceName}",'
        self.uInterFaceListSettingString=self.uInterFaceListSettingString[:-1]

    def GetInterface(self,uInterFaceName:str) -> cBaseInterFace:
        """
        Returns an cInterface class

        :param str uInterFaceName: The name of the interface
        :return: The interface class (cBaseInterface)
        """
        return cast(cBaseInterFace,self.dObjects.get(uInterFaceName))


    def LoadInterface(self,uInterFaceName:str) -> Union[cModule,None]:
        """
        Loads an interface

        :param str uInterFaceName: The name of the interface
        :return: The interface module (not cBaseInterface)
        """

        uInterFaceName:str
        if uInterFaceName in self.dObjects:
            return self.dModules.get(uInterFaceName)

        if uInterFaceName=='':
            return None
        Logger.info ('Interfaces: Loading Interface: '+uInterFaceName)
        oFnInterfacePy:cFileName  = cFileName(Globals.oPathInterface + uInterFaceName) + 'interface.py'
        oFnInterface:cFileName    = cFileName(oFnInterfacePy)

        if not oFnInterface.Exists():
            LogError(uMsg='Interfaces: Fatal Error Loading Interface,  Interface not found: '+uInterFaceName)
            return None

        try:
            # noinspection PyDeprecation
            oModule=Globals.oModuleLoader.LoadModule(oFnModule=oFnInterface,uModuleName='cInterface' + '_' + uInterFaceName)
            if oModule is None:
                ShowErrorPopUp(uTitle='Fatal Error',uMessage=LogError(uMsg=f'Interfaces: Cannot load Interface: {uInterFaceName}'), bAbort=True)
            else:
                self.dModules[uInterFaceName] = oModule
                oInterface: cBaseInterFace=oModule.GetClass('cInterface')()
                oInterface.Init(uInterFaceName, oFnInterface)
                self.dObjects[uInterFaceName]=oInterface
            return oModule
        except Exception as e:
            ShowErrorPopUp(uTitle='Fatal Error',uMessage=LogError(uMsg=f'Interfaces: Fatal Error Loading Interface: {uInterFaceName}',oException=e), bAbort=True)
            return None

    def RegisterInterFaces(self,uInterFaceName:str,fSplashScreenPercentageStartValue:float) -> None:

        """ we do it here, as we load only used interfaces, which we know after loading the definition """

        fPercentageStep: float
        fPercentage: float

        Logger.debug ('Interfaces: Register Interfaces')

        SetVar(uVarName="FKT_ResumeInterFaceForSetting_parameter_interfacename",oVarValue="")
        SetVar(uVarName="FKT_PauseInterFaceForSetting_parameter_interfacename", oVarValue="")

        fSplashScreenPercentageRange:float=10.0

        if not uInterFaceName:
            fPercentage=fSplashScreenPercentageStartValue
            if len(self.dUsedInterfaces)>0:
                fPercentageStep=fSplashScreenPercentageRange/len(self.dUsedInterfaces)
            else:
                fPercentageStep=fSplashScreenPercentageRange

            # Scheduling Register Interface
            aActions:List[cAction]=Globals.oEvents.CreateSimpleActionList(aActions=[{'name':'Show Message the we register the interfaces','string':'showsplashtext','maintext':'$lvar(409)'}])

            #for Interface
            for uInterFaceName in self.aObjectNameList:
                for uKey in self.dUsedInterfaces:
                    uKey2=ReplaceVars(uKey)
                    if uKey2==uInterFaceName and uInterFaceName!='':
                        fPercentage += fPercentageStep
                        Globals.oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'name':'Update Percentage and Interface Name','string':'showsplashtext','subtext':uKey2,'percentage':str(fPercentage)},
                                                                                             {'name':'Register the Interface','string':'registerinterfaces','interfacename':uKey2}
                                                                                            ])
                        break
            Globals.oEvents.ExecuteActionsNewQueue(aActions=aActions,oParentWidget=None,uQueueName="registerinterfaces")
        else:
            self.LoadInterface(uInterFaceName)


    def DiscoverAll(self,uInterFaceName:str='', uConfigName:str='', bGui:bool = False, bForce:bool = False) -> eReturnCode:
        # bForce not used (by now)
        aActions: List[Dict]
        oInterFace: cBaseInterFace
        oSetting: cBaseInterFaceSettings
        if uInterFaceName == '':
            aActions=[]
            for uInterFaceName in self.dObjects:
                oInterFace=cast(cBaseInterFace,self.dObjects[uInterFaceName])
                if oInterFace.oObjectConfig.oConfigParser.filename =='':
                    oInterFace.oObjectConfig.LoadConfig()
                for uConfigName in oInterFace.oObjectConfig.oConfigParser.sections():
                    if uConfigName != 'DEVICE_DEFAULT':
                        oSetting=oInterFace.GetSettingObjectForConfigName(uConfigName=uConfigName)
                        if bForce:
                            oSetting.aIniSettings.uOldDiscoveredIP = ''
                        if oSetting.aIniSettings.uHost=='discover' and oSetting.aIniSettings.uOldDiscoveredIP  == '':
                            Globals.oEvents.AddToSimpleActionList(aActionList=aActions, aActions=[{'name': 'Discover single with gui', 'string': 'discover', 'interface': uInterFaceName, 'configname': uConfigName, 'gui': '1'}])
            Globals.oEvents.ExecuteActionsNewQueue(aActions=aActions,oParentWidget=None,uQueueName="discoverall")
            return eReturnCode.Success
        elif bGui:
            aActions=[]
            uAlias = Globals.oDefinitions.FindDefinitionAliasForInterfaceConfiguration(uInterFaceName=uInterFaceName, uConfigName=uConfigName)
            uDetail = f'\n\n{uAlias}\n{uInterFaceName}:{uConfigName}'
            Globals.oEvents.AddToSimpleActionList(aActionList=aActions, aActions=[{'name': 'And Discover', 'string': 'call DiscoverSingle', 'DISCOVERINTERFACE': uInterFaceName, 'DISCOVERCONFIG': uConfigName, 'DISCOVERDETAILS': uDetail, 'gui':'0'}])
            Globals.oEvents.ExecuteActionsNewQueue(aActions=aActions,oParentWidget=None,uQueueName="discoverall_gui")
            return eReturnCode.Success
        else:
            oInterFace = self.GetInterface(uInterFaceName)
            if oInterFace:
                oSetting = oInterFace.GetSettingObjectForConfigName(uConfigName=uConfigName)
                if oSetting:
                    if oSetting.Discover():
                        return eReturnCode.Success
        return eReturnCode.Error

    def CreateActionsForInterfaces(self, uFunctionName:str, uFilter:str)  -> eReturnCode:
        Logger.debug ('Interfaces: Create Interfaces Action Loop')

        oInterFace: cBaseInterFace
        oConfig: cBaseInterFaceSettings
        iCount:int = 0

        uXMLString: str = ''
        uXMLString += '<?xml version="1.0" encoding="UTF-8"?>\n'
        uXMLString += '<includes  xmlns:xi="http://www.w3.org/2001/XInclude">\n'
        uXMLString += '<actions xmlns:xi="http://www.w3.org/2001/XInclude">\n'
        uXMLString += f'<action name="{uFunctionName}" replaceoption="replaceexisting">\n'
        # uXMLString += '<action name="Safe Current Page Name (loop throug all interfaces)" string="setvar TMPPAGENAME1=$var(CURRENTPAGE)" />\n'
        # uXMLString += '<action name="Show Waitbox" string="showpage Page_Wait" effect="no" condition="$var(CURRENTPAGE)!=Page_Wait" />\n'

        for uInterFaceName in self.dObjects:
            oInterFace = cast(cBaseInterFace, self.dObjects[uInterFaceName])
            oInterFace.oObjectConfig.LoadConfig()
            for uConfigName in oInterFace.oObjectConfig.oConfigParser.sections():
                oConfig = oInterFace.GetSettingObjectForConfigName(uConfigName=uConfigName)
                if ((oConfig.aIniSettings.bNeedsPause and "needspause" in uFilter) or
                    (oConfig.aIniSettings.bNeedsResume and "needsresume" in uFilter) or
                    (oConfig.aIniSettings.bNeedsRestore and "needsrestore" in uFilter) or
                    (oConfig.aIniSettings.bNeedsDeInit and "needsdeinit" in uFilter) or
                    "all" in uFilter):
                    uIsAlreadyIn=f'interfacename="{uInterFaceName}" configname="{uConfigName}"'
                    if not uIsAlreadyIn in uXMLString and oConfig.bIsUsed:
                        iCount += 1
                        uXMLString += f'<action name="Call Interface Function" string="call $par(INTERFACEFUNCTION)" interfacename="{uInterFaceName}" configname="{uConfigName}" /> \n'
        # uXMLString += '<action name="Remove Wait Page (loop throug all interfaces)" string="showpage $var(TMPPAGENAME1)" effect="no" condition="$var(TMPPAGENAME1)!=Page_Wait" />\n'
        # uXMLString += '<action name="Restore Current Page Name (loop throug all interfaces)" string="setvar $var(CURRENTPAGE)=$var(TMPPAGENAME1)" condition="$var(TMPPAGENAME1)!="/>\n'
        uXMLString += '</action>\n'
        uXMLString += '</actions>\n'
        uXMLString += '</includes>\n'

        if iCount==0:
            uXMLString: str = ''
            uXMLString += '<?xml version="1.0" encoding="UTF-8"?>\n'
            uXMLString += '<includes  xmlns:xi="http://www.w3.org/2001/XInclude">\n'
            uXMLString += '<actions xmlns:xi="http://www.w3.org/2001/XInclude">\n'
            uXMLString += f'<action name="{uFunctionName}" replaceoption="replaceexisting">\n'
            uXMLString += f'<action name="Noactions for {uFilter}" string="noaction"/>\n'
            uXMLString += '</action>\n'
            uXMLString += '</actions>\n'
            uXMLString += '</includes>\n'

        oET_Root: Element = Orca_FromString(uET_Data=uXMLString, oDef=None, uFileName="internal")
        Globals.oActions.LoadActionsSub(oET_Root=oET_Root, uSegmentTag='actions', uListTag='action', dTargetDic=Globals.oActions.dActionsCommands, uFileName="internal")

        return eReturnCode.Success

