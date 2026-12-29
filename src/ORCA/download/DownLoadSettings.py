# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                                     import List
from typing                                     import Optional
from typing                                     import Tuple


from kivy.event                                 import EventDispatcher
from kivy.uix.settings                          import Settings as KivySettings
from kivy.logger                                import Logger
from kivy.clock                                 import Clock

from ORCA.Globals                               import Globals
from ORCA.action.Action                         import cAction
from ORCA.download.DownloadObject               import cDownLoadObject
from ORCA.download.Repository                   import oRepository
from ORCA.download.RepEntry                     import cRepEntry
from ORCA.settings.setttingtypes.Public         import RegisterSettingTypes
from ORCA.ui.ShowErrorPopUp                     import ShowErrorPopUp
from ORCA.ui.ShowErrorPopUp                     import ShowMessagePopUp
from ORCA.utils.ConfigHelpers                   import Config_GetDefault_Str
from ORCA.utils.FileName                        import cFileName
from ORCA.utils.LogError                        import LogError
from ORCA.utils.typeconvert                     import ToDic
from ORCA.utils.wait.StopWait                   import StopWait
from ORCA.vars.Replace                          import ReplaceVars
from ORCA.vars.Access                           import SetVar
from ORCA.vars.Access                           import GetVar


__all__ = ['cDownLoad_Settings']

class cDownLoad_Settings(EventDispatcher):
    """ Reprensation of the settings tab """
    def __init__(self, *args, **kwargs):
        super(cDownLoad_Settings, self).__init__(*args, **kwargs)
        self.aSubReps:List[Tuple]                       = Globals.aRepNames
        self.oSetting:Optional[KivySettings]            = None
        # aQueue = queue of all repository items to load (just for reference, names only)
        self.aQueue:List[str]                           = []
        # aItemQueue = queue of all files to load (full json string)
        self.aItemQueue:List[str]                       = []
        self.uLast:str                                  = ''
        self.bForce:bool                                = False
        # we update all installed repositories after a new ORCA version has been installed
        self.bOrcaUpdate:bool                           = False

    def LoadDirect(self,*,uDirect:str, bForce:bool) -> None:
        """ Directly loads a Resources """
        self.bForce  = bForce
        self.On_ConfigChange(None, None, '', 'button_add_resource', uDirect)

    def UpdateAllInstalledRepositories(self,*,bForce:bool,bOrcaUpdate:bool) -> None:
        """
        Update all installed repositories
        bOrcaUpdate: we got called after a new ORCA version has been installed:
                     no restart after definition downloads (the caller restarts), errors are set to the var REPOSITORYUPDATEERROR
        """

        del self.aQueue[:]
        del self.aItemQueue[:]
        self.bForce=bForce
        self.bOrcaUpdate=bOrcaUpdate

        for oInstalledRepKey in Globals.dInstalledReps:
            Logger.debug('Schedule to update '+oInstalledRepKey)
            oInstalledRep=Globals.dInstalledReps[oInstalledRepKey]
            self.CreateDownloadQueueForRepositoryItem(uRepType=oInstalledRep.uType,uRepName=oInstalledRep.uName)
        self.DownloadDownloadQueue()

    def ConfigDownLoadSettings(self,*,oSetting:KivySettings) -> KivySettings:
        """  Creates the settings tab for download """
        self.oSetting               = oSetting
        self.bForce                 = False
        uSettingsJSONResources:str  = '[{"type": "title","title": "$lvar(694)" },\n'
        iNumber:int                 = 0
        uURL:str
        uSubRep:str

        RegisterSettingTypes(oSetting)

        for uURL in Globals.aRepositories:
            if not uURL=='':
                uSettingsJSONResources+= f'{{"type": "bool","title": "$lvar(695) {iNumber:d}","desc": "{uURL}","section": "ORCA","key": "repository_state{iNumber:d}"}},\n'
            iNumber+=1

        uSettingsJSONResources    +='{"type": "buttons","title": "$lvar(696)","desc": "$lvar(697)","section": "ORCA","key": "button_load_resources","buttons":[{"title":"$lvar(5016)","id":"button_load_resources"}]}]\n'

        aSubList2:List = sorted(oRepository.aRepEntries, key=lambda entry: entry.uName)

        for uSubRep in self.aSubReps:
            aSubList = [oEntry for oEntry in aSubList2 if oEntry.uRepType == uSubRep[1]]
            if len(aSubList)>0:
                uSettingsJSON   = '['
                for oEntry in aSubList:
                    uDescription:str = ''
                    if len(oEntry.oDescriptions.dDescriptions)>0:
                        uDescription=oEntry.oDescriptions.dDescriptions.get(Globals.uLanguage)
                        if uDescription is None:
                            uDescription=oEntry.oDescriptions.dDescriptions.get('English')
                        if uDescription is None:
                            for uKey in oEntry.oDescriptions.dDescriptions:
                                uDescription=oEntry.oDescriptions.dDescriptions[uKey]
                                break
                    uSettingsJSON  +=   '{"type": "buttons","title": "%s ","desc": "%s %s:%s","section": "ORCA","key": "button_add_resource","buttons":[{"title":"$lvar(5016)","id":"button:%s:%s"}]},' % (oEntry.uName,uDescription,'$lvar(673)',oEntry.uVersion,uSubRep[1] ,oEntry.uName)
                uSettingsJSON:str=uSettingsJSON[:-1]+ ']'
                oSetting.add_json_panel(ReplaceVars(uSubRep[0]),  None, data=ReplaceVars(uSettingsJSON))

        oSetting.add_json_panel('Resources', Globals.oOrcaConfigParser, data=ReplaceVars(uSettingsJSONResources))
        oSetting.bind(on_close         = self.On_SettingsClose)
        oSetting.bind(on_config_change = self.On_ConfigChange)

        return oSetting

    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def On_SettingsClose(self,oSetting:KivySettings) -> bool:
        """ Called when the setting is called """
        Globals.oNotifications.SendNotification(uNotification='closesetting_download')
        oRepository.CancelLoading()
        Clock.schedule_once(Globals.oApp.fdo_config_change_load_definition,0.2)
        return True

    def LoadRepositoryDirectory(self,*,bDoNotExecute:bool) -> List[cAction]:
        """ Loads the directory of a repository """
        aActions:List[cAction] = []
        if len(oRepository.aRepEntries)==0:
            for i in range(Globals.iCntRepositories):
                uRepKey='repository_state'+str(i)
                uRepUrl=Globals.aRepositories[i]
                if not uRepUrl=='':
                    if Config_GetDefault_Str(oConfig=Globals.oOrcaConfigParser, uSection='ORCA', uOption=uRepKey, vDefaultValue='0')!= '0':
                        oRepository.Init()
                        aActions+= oRepository.LoadAllSubReps(uPath=ReplaceVars(uRepUrl),uSource=GetSourceKey(uRepUrl),aSubReps=self.aSubReps, bDoNotExecute=bDoNotExecute)
        return aActions

    # noinspection PyUnusedLocal
    def On_ConfigChange(self,oSettings:Optional[KivySettings], oConfig, uSection:str, uKey:str, uValue:str) -> bool:
        """ Handles a change of a setting element """

        if uKey=='button_load_resources':
            self.LoadRepositoryDirectory(bDoNotExecute=False)
        elif uKey=='button_add_resource':
            self.uLast=uValue
            self.bOrcaUpdate=False
            uTmp,uRepType,uRepName=uValue.split(':')
            del self.aQueue[:]
            del self.aItemQueue[:]
            self.CreateDownloadQueueForRepositoryItem(uRepType=uRepType,uRepName=uRepName)
            self.DownloadDownloadQueue()

        elif uKey.startswith('repository_state'):
            pass
        else:
            ShowMessagePopUp(uMessage='$lvar(5011)')
        return True

    def DownloadDownloadQueue(self) -> None:
        """ starts to load the complete queue """

        uRep: str
        tRep: Tuple
        bDoRestart:bool = False
        bDoRefresh:bool = False

        if "setting" in Globals.oTheScreen.uCurrentPageName.lower():
            bDoRefresh=True

        oEvents=Globals.oEvents

        for uRep in self.aQueue:
            if uRep.startswith('definitions'):
                bDoRestart=True

        aActions:List[cAction]=oEvents.CreateSimpleActionList(aActions=[{'string':'setvar','varname':'DOWNLOADERROR','varvalue':'0'},
                                                                        {'string':'showprogressbar', 'cmd_type':'new', 'title':'$lvar(5015)','message':'Load File','max':'100'}])

        for uItem in self.aItemQueue:
            uType:str=ToDic(uItem)['Type']
            uPrettyRepName:str='?'
            for tRep in Globals.aRepNames:
                if tRep[1]==uType:
                    uPrettyRepName=ReplaceVars(tRep[0])
                    break

            uName:str='%s: %s' % (uPrettyRepName,ToDic(uItem)['Name'])
            oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'showprogressbar','cmd_type':'update','message':uName,'current':'0'}])
            if self.bOrcaUpdate:
                self.AddOrcaUpdateItemActions(aActions=aActions,uItem=uItem,uName=uName)
            else:
                oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'loadresource','resourcereference':uItem,'condition':'$var(DOWNLOADERROR)==0'}])

        oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'showprogressbar','cmd_type':'close'}])

        # after a new ORCA version the caller handles errors and the restart
        if not self.bOrcaUpdate:
            oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'showquestion','title':'$lvar(595)','message':'$lvar(698)','actionyes':'dummy','condition':'$var(DOWNLOADERROR)==1'}])

            if bDoRefresh and not bDoRestart:
                oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'updatewidget','widgetname':'SettingsDownload'}])

            if bDoRestart:
                oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'restartafterdefinitiondownload','condition':'$var(DOWNLOADERROR)==0'}])

        #Execute the Queue
        StopWait()
        oEvents.ExecuteActionsNewQueue(aActions=aActions,oParentWidget=None,uQueueName="downloadqueue")

    # noinspection PyMethodMayBeStatic
    def AddOrcaUpdateItemActions(self,*,aActions:List[cAction],uItem:str,uName:str) -> None:
        """
        Adds the actions to load a single item after a new ORCA version has been installed
        An error on an item of the ORCA repository (core) fails the update and stops further downloads
        An error on an item of other sources just keeps the installed files, the item is added to the var REPOSITORYUPDATESKIPPED
        """
        oEvents = Globals.oEvents
        oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'loadresource','resourcereference':uItem,'condition':'$var(REPOSITORYUPDATEERROR)==0'}])
        if ToDic(uItem).get('Source','') == GetCoreSource():
            oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'setvar','varname':'REPOSITORYUPDATEERROR','varvalue':'1','condition':'$var(DOWNLOADERROR)==1'}])
        else:
            oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'modifyvar','varname':'REPOSITORYUPDATESKIPPED','operator':'concatenate','parameter1':'\n'+uName,'condition':'$var(DOWNLOADERROR)==1'}])
        oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'setvar','varname':'DOWNLOADERROR','varvalue':'0'}])

    def CreateDownloadQueueForRepositoryItem(self,*,uRepType:str,uRepName:str) -> None:
        """ we need to prevent an endless recursion on dependencies, so we need to track, what we already have """

        oDownLoadObject:cDownLoadObject = cDownLoadObject()
        uRef:str                        = uRepType+uRepName
        aEntry:List                     = []

        if not uRef in self.aQueue:
            self.aQueue.append(uRef)

            for oEntry in oRepository.aRepEntries:
                if oEntry.uRepType == uRepType and oEntry.uName==uRepName:
                    aEntry.append(oEntry)

            # aSubList:List = [oEntries for oEntries in oRepository.aRepEntries    if oEntries.uRepType == uRepType]
            # aEntry:List   = [oEntries for oEntries in aSubList                   if oEntries.uName == uRepName]

            if len(aEntry)>0:
                oEntry=SelectEntryBySource(aEntry=aEntry, uSource=GetInstalledSource(uType=uRepType,uName=uRepName))

                iInstalledVersion:int = GetInstalledVersion(uType=uRepType,uName=uRepName)

                if (oEntry.iVersion > iInstalledVersion) or self.bForce:

                    for oDependency in oEntry.aDependencies:
                        self.CreateDownloadQueueForRepositoryItem(uRepType=oDependency.uType,uRepName=oDependency.uName)

                    for oSource in oEntry.aSources:
                        oDownLoadObject.dPars['Url']     = oSource.uSourceFile
                        oDownLoadObject.dPars['Dest']    = str(cFileName(Globals.oPathTmp) + 'download.xml')
                        oDownLoadObject.dPars['Target']  = oSource.uTargetPath
                        oDownLoadObject.dPars['Type']    = uRepType
                        oDownLoadObject.dPars['Name']    = uRepName
                        oDownLoadObject.dPars['Version'] = oEntry.iVersion
                        oDownLoadObject.dPars['Finalize']= 'FILE ZIP'
                        oDownLoadObject.dPars['Source']  = oEntry.uSource

                        uString:str = oDownLoadObject.ToString()
                        if uString not in self.aItemQueue:
                            self.aItemQueue.append(uString)

#                    for oDependency in oEntry.aDependencies:
#                        self.CreateDownloadQueueForRepositoryItem(uRepType=oDependency.uType,uRepName=oDependency.uName)
                else:
                    Logger.info(f'Skipping download of repository type:{uRepType} Resource:{uRepName}, Resource version [{oEntry.iVersion:d}] not newer than installed version [{iInstalledVersion:d}]')

            elif self.bOrcaUpdate:
                self.HandleMissingEntryOnOrcaUpdate(uRepType=uRepType,uRepName=uRepName)
            else:
                LogError(uMsg=f'can\'t find Resource in Resourcelist: [{uRepType}] {uRepName}')
                ShowErrorPopUp(uMessage=f'can\'t find Resource in Resourcelist: [{uRepType}] {uRepName}')

    # noinspection PyMethodMayBeStatic
    def HandleMissingEntryOnOrcaUpdate(self,*,uRepType:str,uRepName:str) -> None:
        """
        An installed item is not in the repositories of the new ORCA version
        If its source has been loaded, the item has been removed from the source: we keep the installed files
        If its source has not been loaded (offline / disabled / not yet updated by its author):
          ORCA repository (core): we can't update it, the update fails
          other sources: we keep the installed files, the item is added to the var REPOSITORYUPDATESKIPPED
        """
        uSource:str = GetInstalledSource(uType=uRepType,uName=uRepName)

        if IsSourceLoaded(uSource=uSource) or uSource == '':
            Logger.warning(f'Repository update: Resource not found in the repository, keeping the installed files: [{uRepType}] {uRepName} Source: [{uSource}]')
        elif uSource == GetCoreSource():
            Logger.error(f'Repository update: ORCA repository not available, can\'t update: [{uRepType}] {uRepName} Source: [{uSource}]')
            SetVar(uVarName='REPOSITORYUPDATEERROR', oVarValue='1')
        else:
            Logger.warning(f'Repository update: Source of resource not available, keeping the installed files: [{uRepType}] {uRepName} Source: [{uSource}]')
            SetVar(uVarName='REPOSITORYUPDATESKIPPED', oVarValue=GetVar(uVarName='REPOSITORYUPDATESKIPPED')+'\n'+f'{uRepType}: {uRepName}')

def GetSourceKey(uUrl:str) -> str:
    """ Returns the url of a repository source, as it is stored for installed items: independent of the ORCA version """
    return uUrl.replace(str(Globals.iVersion),'$var(REPVERSION)')

def GetCoreSource() -> str:
    """ Returns the source key of the ORCA repository (always the first repository) """
    if len(Globals.aRepositories) == 0:
        return ''
    return GetSourceKey(Globals.aRepositories[0])

def IsSourceLoaded(*,uSource:str) -> bool:
    """ Checks, if the repository directory contains entries from the given source """
    for oEntry in oRepository.aRepEntries:
        if oEntry.uSource == uSource:
            return True
    return False

def SelectEntryBySource(*,aEntry:List[cRepEntry],uSource:str) -> cRepEntry:
    """ Selects the entry from the given source, if not available (or no source given) the first entry """
    for oEntry in aEntry:
        if oEntry.uSource == uSource:
            return oEntry
    if uSource != '':
        Logger.warning(f'Repository: [{aEntry[0].uRepType}] {aEntry[0].uName} not found in the installed source [{uSource}], using source [{aEntry[0].uSource}]')
    return aEntry[0]

def GetInstalledSource(*,uType:str,uName:str) -> str:
    """ Gets the source of an installed repository element, empty if not installed """
    oRep = Globals.dInstalledReps.get(f'{uType}:{uName}')
    if oRep is None:
        return ''
    return oRep.uSource

def GetInstalledVersion(*,uType:str,uName:str) -> int:
    """ Gets the installed version of a repository element """
    uKey:str    = f'{uType}:{uName}'
    oRep        = Globals.dInstalledReps.get(uKey)
    iVersion:int
    if not oRep is None:
        iVersion=oRep.iVersion
    else:
        iVersion=0
    return iVersion

