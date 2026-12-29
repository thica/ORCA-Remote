# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                     import List
from typing                     import Dict
from typing                     import Union
from typing                     import Optional
from typing                     import cast
from dataclasses                import dataclass
from dataclasses                import field
from kivy.logger                import Logger
from ORCA.ui.ShowErrorPopUp     import ShowErrorPopUp
from ORCA.utils.FileName        import cFileName
from ORCA.utils.Path            import cPath
from ORCA.utils.LogError        import LogError
from ORCA.vars.Access           import SetVar
from ORCA.scripts.BaseScript    import cBaseScript
from ORCA.settings.BaseObject import cBaseObjects
from ORCA.actions.ReturnCode    import eReturnCode

from xml.etree.ElementTree import Element
from ORCA.utils.XML import Orca_FromString

from ORCA.Globals import Globals


__all__ = ['cScriptSettingPlugin', 'cScripts']

@dataclass
class cScriptSettingPlugin:
     uScriptName:str    = ''
     uSettingName:str   = ''
     uSettingPage:str   = ''
     uSettingTitle:str  = ''
     aSettingJson:List  = field(default_factory=list)

class cScripts(cBaseObjects):
    """ container for all scripts """
    def __init__(self):
        cBaseObjects.__init__(self,uType='SCRIPTS',uPrefix='SCRIPTS')
        self.aObjectNameListWithConfig:List[str]                    = [] # list of all names of all scripts, which have configs
        self.dScriptPathList:Dict[str,cPath]                        = {} # dict of all script paths of all scripts
        self.dScriptSettingPlugins:Dict[str,cScriptSettingPlugin]   = {} # dict of all settings to pulled into the various setting pages (optional)

    def Clear(self) -> None:
        """ Removes all loaded scripts (eg on restart). Scripts are unregistered before (eg to stop their timers) """
        for uScriptName, oScript in list(self.dObjects.items()):
            if hasattr(oScript,'UnRegister'):
                try:
                    oScript.UnRegister()
                except Exception as e:
                    LogError(uMsg=f'Error on UnRegister of {uScriptName}',oException=e)
        super().Clear()
        del self.aObjectNameListWithConfig[:]
        self.dScriptSettingPlugins.clear()

    def RegisterScriptInSetting(self,uScriptName:str,oScriptSettingPlugin:cScriptSettingPlugin) -> None:
        """ Registers a plugin for the Orca Settings"""
        self.dScriptSettingPlugins[uScriptName]=oScriptSettingPlugin

    def LoadScriptList(self,*,oPath:Optional[cPath]=None)->None:
        """ loads a list of all scripts """

        aObjectNameList:List[str]
        oFolderPath:cPath
        oPathScriptSkinElements:cPath
        oRealPath:cPath
        uScriptName:str
        uScriptNameFolder:str

        if oPath is None:
            oRealPath = Globals.oPathScripts
        else:
            oRealPath = cast(cPath,oPath)

        if oRealPath == Globals.oPathScripts:
            Logger.debug ('Scripts: Loading Script List')

        aObjectNameList = oRealPath.GetFolderList()
        for uScriptNameFolder in aObjectNameList:
            oFolderPath=cPath(oRealPath)+uScriptNameFolder
            if (cFileName(oFolderPath)+'script.py').Exists():
                self.aObjectNameList.append(uScriptNameFolder)
                self.dScriptPathList[uScriptNameFolder]=oFolderPath
            else:
                self.LoadScriptList(oPath=oFolderPath)

        if oRealPath == Globals.oPathScripts:
            self.aObjectNameList.sort(key = lambda x: x)
            for uScriptName in self.aObjectNameList:
                SetVar(uVarName=f'SCRIPTPATH[{uScriptName}]',oVarValue=str(self.dScriptPathList[uScriptName]))
                oPathScriptSkinElements = self.dScriptPathList[uScriptName]+'elements'
                oPathCheck              = oPathScriptSkinElements + ('skin_' + Globals.uSkinName)
                if oPathCheck.Exists():
                    oPathScriptSkinElements = oPathCheck
                else:
                    oPathScriptSkinElements = oPathScriptSkinElements + 'skin_default'
                SetVar(uVarName=f'SCRIPTPATHSKINELEMENTS[{uScriptName}]' , oVarValue=str(oPathScriptSkinElements))

    def LoadScripts(self) -> None:
        """ Loads all scripts """

        uScriptName:str

        for uScriptName in self.aObjectNameList:
            self.LoadScript(uScriptName=uScriptName)

    def LoadScript(self,uScriptName:str) ->Optional[cBaseScript]:
        """
        Loads a script (if not already loaded)

        :rtype: module
        :param str uScriptName: Name of the script to load
        :return: The loaded (or cached) script
        """

        if uScriptName in self.dObjects:
            return self.dModules.get(uScriptName)

        if uScriptName=='':
            return None

        Logger.info ('Scripts: Loading Script: '+uScriptName)

        #in case we have downloaded a script as a dependency on install, make it available
        if self.dScriptPathList.get(uScriptName) is None:
            self.LoadScriptList()
        oFnScriptPy:cFileName     = cFileName(self.dScriptPathList[uScriptName]) + 'script.py'
        oFnScript:cFileName       = cFileName(oFnScriptPy)

        if not oFnScript.Exists():
            return None

        try:
            oModule                     = Globals.oModuleLoader.LoadModule(oFnModule=oFnScript, uModuleName=f'cScript_{uScriptName}')
            self.dModules[uScriptName]  = oModule
            oScript:cBaseScript         = oModule.GetClass('cScript')()
            oScript.Init(uScriptName, oFnScript)
            self.dObjects[uScriptName]  = oScript
            if oScript.uIniFileLocation != 'none':
                self.aObjectNameListWithConfig.append(uScriptName)
            return oModule
        except Exception as e:
            ShowErrorPopUp(uMessage=LogError(uMsg=f'Scripts: Fatal Error Loading Script: {uScriptName} :',oException=e))
            return None

    def GetScript(self,uScriptName:str) -> cBaseScript:
        """
        Returns an cBaseScript class

        :param str uScriptName: The name of the Script
        :return: The script class (cBaseScript)
        """
        return cast(cBaseScript,self.dObjects.get(uScriptName))

    def GetScriptListForScriptType(self, uType:str) -> List[str]:
        """ gets a list a scripts for a specific script type """
        uScriptName:str
        aResult:List[str]=[]
        #Load all Scripts
        for uScriptName in self.aObjectNameList:
            self.LoadScript(uScriptName)

        for uScriptName in self.aObjectNameList:
            if uScriptName in self.dObjects:
                if cast(cBaseScript,self.dObjects[uScriptName]).uType==uType:
                    aResult.append(uScriptName)
        self._SortScripts(aResult)
        return aResult

    def _SortScripts(self,aScriptList:List[str]):
        """ Sorts the Scriptlist """
        u:int
        iIndex:int
        iIndex2:int
        uSortOrder:str
        tElements:List[str]
        bFound:bool
        uSortOrder:str
        uScriptName:str

        if len(aScriptList)>1:
            for u in range(3): #do it three times
                for iIndex in range(len(aScriptList)):
                    uSortOrder = cast(cBaseScript,self.dObjects[aScriptList[iIndex]]).uSortOrder
                    if uSortOrder == 'first':
                        aScriptList[0],aScriptList[iIndex] = aScriptList[iIndex],aScriptList[0]
                    elif uSortOrder == 'last':
                        aScriptList[-1], aScriptList[iIndex] = aScriptList[iIndex], aScriptList[-1]
                    elif uSortOrder == 'auto':
                        pass
                    else:
                        aElements = uSortOrder.split(':')
                        if len(aElements)==2:
                            uSortOrder  = aElements[0]
                            uScriptName = aElements[1]
                            bFound      = False
                            iIndex2     = -1
                            for iIndex2 in range(len(aScriptList)):
                                if self.dObjects[aScriptList[iIndex2]].uObjectName == uScriptName:
                                    bFound = True
                                    break
                            if bFound:
                                if uSortOrder == 'before':
                                    if iIndex2 > 0:
                                        aScriptList[iIndex2-1], aScriptList[iIndex] = aScriptList[iIndex], aScriptList[iIndex2-1]
                                    else:
                                        aScriptList[0], aScriptList[1] = aScriptList[1], aScriptList[0]
                                        aScriptList[0], aScriptList[iIndex] = aScriptList[iIndex], aScriptList[0]
                                if uSortOrder == 'after':
                                    if iIndex2 < len(aScriptList):
                                        aScriptList[iIndex2+1], aScriptList[iIndex] = aScriptList[iIndex], aScriptList[iIndex2+1]
                                    else:
                                        aScriptList[-1], aScriptList[-2] = aScriptList[-2], aScriptList[-1]
                                        aScriptList[-1], aScriptList[iIndex] = aScriptList[iIndex], aScriptList[-1]

    def RunScript(self,uScriptName:str,*args, **kwargs) -> Union[Dict,None]:
        """ runs a script """
        oScript:cBaseScript = self.LoadScript(uScriptName)
        if oScript:
            return self.GetScript(uScriptName).RunScript(*args,**kwargs)
        LogError (uMsg='Script '+uScriptName+': not found')
        return {}

    def RegisterScriptGroup(self,*,uName:str)-> None:
        uScriptName:str
        aScripts:List[str] = self.GetScriptListForScriptType(uName)
        for uScriptName in aScripts:
            self.RunScript(uScriptName,**{'caller':'appstart'})

    def CreateActionsForScripts(self, uFunctionName:str, uFilter:str)  -> eReturnCode:

        Logger.debug ('Scripts: Create Scripts Action Loop')

        # oSetting: cBaseScriptSettings = self.GetSettingObjectForConfigName(uConfigName=uConfigName)

        oScript: cBaseScript
        iCount:int = 0

        uXMLString: str = ''
        uXMLString += '<?xml version="1.0" encoding="UTF-8"?>\n'
        uXMLString += '<includes  xmlns:xi="http://www.w3.org/2001/XInclude">\n'
        uXMLString += '<actions xmlns:xi="http://www.w3.org/2001/XInclude">\n'
        uXMLString += f'<action name="{uFunctionName}" replaceoption="replaceexisting">\n'
        uXMLString += '<action name="Safe Current Page Name (loop throug all Scripts)" string="setvar TMPPAGENAME1=$var(CURRENTPAGE)" />\n'

        for uScriptName in self.dObjects:
            oScript = cast(cBaseScript, self.dObjects[uScriptName])
            if ((oScript.bNeedsPause and "needspause" in uFilter) or
                (oScript.bNeedsResume and "needsresume" in uFilter) or
                (oScript.bNeedsRestore and "needsrestore" in uFilter) or
                (oScript.bNeedsDeInit and "needsdeinit" in uFilter) or
                "all" in uFilter):
                uIsAlreadyIn=f'scriptname="{uScriptName}"'
                if not uIsAlreadyIn in uXMLString and oScript.bIsUsed:
                    iCount += 1
                    uXMLString += f'<action name="Call Script Function" string="call $par(SCRIPTFUNCTION)" scriptname="{uScriptName}" configname="dummy" /> \n'
        # uXMLString += '<action name="Remove Wait Page (loop throug all scripts)" string="showpage $var(TMPPAGENAME1)" effect="no" condition="$var(TMPPAGENAME1)!=Page_Wait" />\n'
        # uXMLString += '<action name="Restore Current Page Name (loop throug all scripts)" string="setvar $var(CURRENTPAGE)=$var(TMPPAGENAME1)" condition="$var(TMPPAGENAME1)!="/>\n'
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
