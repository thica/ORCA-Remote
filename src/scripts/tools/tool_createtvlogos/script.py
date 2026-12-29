# -*- coding: utf-8 -*-
#

"""
    ORCA Open Remote Control Application
    Copyright (C) 2013-2027  Carsten Thielepape
    Please contact me by : https://www.orca-remote.org

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""
from typing                                 import Dict
from typing                                 import Optional
from typing                                 import List
from typing                                 import Union
from typing                                 import Callable
from collections                            import OrderedDict
import json
import xml.etree.ElementTree                as ET
from operator                               import itemgetter

from time                                   import time
from kivy.logger                            import Logger
from kivy.cache                             import Cache
from kivy.clock                             import Clock
from ORCA.scripts.Scripts                   import cScriptSettingPlugin
from ORCA.scripttemplates.Template_Tools    import cToolsTemplate
from ORCA.ui.ProgressBar                    import cProgressBar
from ORCA.utils.FileName                    import cFileName
from ORCA.utils.Path                        import cPath
from ORCA.utils.Tar                         import cTarFile
from ORCA.utils.Wildcard                    import MatchWildCard
from ORCA.utils.ScreenUpdateWorker          import ScreenUpdateWorker
from ORCA.ui.ShowErrorPopUp                 import ShowErrorPopUp, ShowMessagePopUp
from ORCA.Globals                           import Globals
from ORCA.action.Action                     import cAction
from ORCA.download.LoadOnlineResource       import cLoadOnlineResource
from ORCA.download.DownloadObject           import cDownLoadObject
from ORCA.vars.Access                       import SetVar
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.vars.Actions                      import Var_DelArray
from ORCA.utils.typeconvert                 import ToList

'''
with open('satnames.json', encoding='utf-8') as f:
    dSatNames = {int(k): v for k, v in json.load(f).items()}

'''

'''
<root>
  <repositorymanager>
    <entry>
      <name>Create TV Logos</name>
      <description language='English'>Helper script to create TV Logos</description>
      <description language='German'>Hilfs - Skript zum Erstellen der TV Logos</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/tools/tool_createtvlogos</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/tool_createtvlogos.zip</sourcefile>
          <targetpath>scripts/tools</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

#duplicate, copied from helper_gettvlogo
def NormalizeReference(*,uReference:str) -> str:
    """
    Helper function to increase the match rate of icon names to channel names by removing blanks and special characters

    :param str uReference: the core reference
    :return: normalized reference
    """

    aParts=uReference.replace('_',':').split(':')
    if len(aParts)>=6:
        uReference = f'{aParts[3]}:{aParts[4]}:{aParts[5]}'
    return uReference


class cPicons:
    def __init__(self,oScript:cToolsTemplate):
        self.uGitHubUrl:str                     = 'https://api.github.com/repos/picons/picons/releases'
        self.uSRPUrl:str                        = 'https://github.com/picons/picons/raw/refs/heads/master/build-source/srp.index'
        self.uPiconUrl:str                      = ''
        self.uCacheName:str                     = 'PICON_SRP'
        self.uCacheKeySRP:str                   = 'srp_index'
        self.uCacheKeyAssets:str                = 'assets'
        self.uCacheKeySatellites: str           = 'satellites'
        self.uFnPiconRefs:str                   = 'srp.orca'
        self.aReleases:Union[List, None]        = []
        self.dPiconListComplete:Dict            = {}
        self.aPiconListComplete: List[Dict]     = []

        self.oDownloader:cLoadOnlineResource    = cLoadOnlineResource()
        self.oFnPicons:cFileName                = cFileName()
        self.oFnSRPIndex:cFileName              = cFileName()
        self.dSRPIndex:Dict[str]                = {}
        self.oFnPiconDescription                = cFileName('info.txt')
        self.oFnSatelliteWhiteList              = cFileName('whitelist.txt')
        self.aActions:List[cAction]             = []
        self.oScript:cScript                    = oScript
        self.oPathSources:Optional[cPath]       = None
        self.uVarNameFile:str                   = 'ORCA_SCRIPT_PICONLOADER_REPOSITORY'
        self.uFlagNameUntarFinshed:str          = 'ORCA_SCRIPT_PICONLOADER_FLAGUNTARFISHED'
        uArrayRootName:str                      = "CREATETVPICONS_ARRAY_"
        self.uArrayName_Dimension1              = uArrayRootName+"DIMENSION1"
        self.uArrayName_Dimension2              = uArrayRootName+"DIMENSION2"
        self.uArrayName_LinkType                = uArrayRootName+"LINKTYPE"
        self.uArrayName_Color                   = uArrayRootName+"COLOR"
        self.uArrayName_PiconType               = uArrayRootName + "PICONTYPE"
        self.uArrayName_RepoType                = uArrayRootName + "REPOTYPE"
        self.dIncludedSats:Dict[str,str]        = {}
        self.dReceiveModes2: Dict[int,str]      = {}
        self.dReceiveModes:Dict[str, int]       = {}
        self.aPrioritaet: List[str]             = []

        self.aNonSat:List[List[Union[str,int]]] =   [
                                                    ['1_EEEE0000',    20000, 'Ant Luxembourg'],
                                                    ['20FA_EEEE0000', 20001, 'Ant France'],
                                                    ['2114_EEEE0000', 20002, 'Ant Germany'],
                                                    ['2174_EEEE0000', 20003, 'Ant Saorview'],
                                                    ['2038_EEEE0000', 20004, 'Ant Belgium'],
                                                    ['22FC_EEEE0000', 20005, 'Ant Thailand'],
                                                    ['233A_EEEE0000', 20006, 'Ant UK Freeview'],
                                                    ['531_EEEE0000',  20007, 'Ant Portugal'],
                                                    ['600_FFFF0000',  20008, 'Cable NLD Ziggo'],
                                                    ['8C9_FFFF0000',  20009, 'Cable NLD Caiway'],
                                                    ['10EF_FFFF0000', 20010, 'Cable NLD Delta'],
                                                    ['25A8_FFFF0000', 20011, 'Cable NLD SKV'],
                                                    ['FFFF',          30000, 'Cable'],
                                                    ['EEEE',          30001, 'Antenna'],
                                                    ['DDDD',          30002, 'IPTV'],
                                                    ['CCCC',          30003, 'STREAM'],
                                                    ]

        self.aPriority= ['All','Cable','Antenna','IPTV','Streams']
        Cache.register(self.uCacheName,10,300)



    def Init(self):
        self.uPiconUrl = ''
        # self.dPiconListComplete.clear()
        # self.aPiconListComplete.clear()
        del self.oDownloader
        self.oDownloader = cLoadOnlineResource()
        self.aActions.clear()
        self.dIncludedSats.clear()
        self.dIncludedSats.clear()
        self.dReceiveModes2.clear()
        self.dReceiveModes.clear()
        self.aPrioritaet.clear()

        uSettingsArrayVarName:str = "tool_createtvlogos_sources"
        # SET the vars for the settings dialog
        Var_DelArray(uVarName=uSettingsArrayVarName+'[]')

        self.aPriority= ['All','Cable','Antenna','IPTV','Streams']
        for iIndex, uMode in enumerate(self.GetSortedReceiveModes()):
            SetVar(uVarName=f'{uSettingsArrayVarName}[{iIndex}]', oVarValue=uMode)

        SetVar(uVarName=self.uVarNameFile, oVarValue='')

    def GetSortedReceiveModes(self) -> List[str]:
        # Duplikate entfernen, Reihenfolge des ersten Auftretens bleibt erhalten
        aModes = sorted(list(dict.fromkeys(self.dReceiveModes2.values())))

        # Zuerst die bekannten Modi in Prioritätsreihenfolge, dann die unbekannten
        aSorted = [uMode for uMode in self.aPriority if uMode in aModes]
        aSorted += [uMode for uMode in aModes if uMode not in self.aPriority]
        return aSorted


    def LoadSatellitesXml(self) -> None:
        """
        reads satellites.xml (can be found on Enigma at /etc/tuxbox)
        we currently do not use the enigma file, we creeate a new one from http://satellites-xml.org/
        """

        aWhiteList:List=[]
        uName:str
        uPos:str
        iPos:int
        aNames:List
        bValid:bool

        bFlag: bool = Cache.get(self.uCacheName, self.uCacheKeySatellites,False)

        if not bFlag:
            try:
                oFnSatelites=cFileName(self.oScript.oPathMyCode)+"satellites.xml"
                oFnWhiteList = cFileName(self.oScript.oPathMyCode) + str(self.oFnSatelliteWhiteList)

                if oFnWhiteList.Exists():
                    oFile = open(str(oFnWhiteList), "r", encoding="utf-8")
                    aWhiteList=json.load(oFile)
                    oFile.close()

                oTree = ET.parse(str(oFnSatelites))
                oRoot = oTree.getroot()
                for oSat in oRoot.findall('sat'):
                    aNames = oSat.get('name').split(' ',1)
                    uName = f'{aNames[1]} ({aNames[0]})'.replace('C-band ','').replace('Ku-band ', '')
                    bValid = True
                    if aWhiteList:
                        if not uName in aWhiteList:
                            bValid = False

                    uPos = oSat.get('position')
                    if uPos is not None and bValid:
                        # degrees = round(int(pos_raw) / 10.0, 1)
                        iPos=int(uPos)
                        self.dReceiveModes[uName] = iPos
                        self.dReceiveModes2[iPos] = uName
                        self.dReceiveModes2[iPos+1] = uName
                        self.dReceiveModes2[iPos-1] = uName

                for aItem in self.aNonSat:
                    self.dReceiveModes[aItem[2]]  = aItem[1]
                    self.dReceiveModes2[aItem[1]] = aItem[2]

                #add some fallbacks and missing Satellites
                # 21.6: "Eutelsat 21B"
                self.dReceiveModes2[216] = self.dReceiveModes2.get(360,'unknown')
                self.dReceiveModes2[330] = self.dReceiveModes2.get(160, 'unknown')
                # Eutelsat 12 West
                self.dReceiveModes2[-125] = "Eutelsat 12 West (12.5W)"
                self.dReceiveModes2[-275] = "Intelsat 907 (27.5W)"
                self.dReceiveModes2[600]  = "Intelsat 904 (60.0e)"
                self.dReceiveModes2[-274] = self.dReceiveModes2.get(-275, 'unknown')
                self.dReceiveModes2[-276] = self.dReceiveModes2.get(-275, 'unknown')
                self.dReceiveModes2[685] = "Intelsat 20 (68.5E)"
                self.dReceiveModes2[684] = self.dReceiveModes2.get(685, 'unknown')
                self.dReceiveModes2[686] = self.dReceiveModes2.get(685, 'unknown')

            except Exception as e:
                Logger.error(f'Cant parse XML file: {e}')
        return

    def UpdatePicons(self):

        """
        Initiate the update of alreqady downloaded picons
        :return: none
        """
        self.Init()
        uPathPicons:str
        aParams: List[Dict] = []
        aPiconFolder:List[str] = Globals.oPathTVLogos.GetFolderList(bFullPath=True)
        iIndex:int
        dParams:Dict

        for uPathPicons in aPiconFolder:
            oPathPicons:cPath = cPath(uPathPicons)
            oFnCheck:cFileName=cFileName(oPathPicons)+self.oFnPiconDescription
            if oFnCheck.Exists():
                oFile = open(str(oFnCheck), "r", encoding="utf-8")
                aParams.append(json.load(oFile))
                oFile.close()
        if len(aParams)==0:
            ShowMessagePopUp(uTitle='Warning',uMessage='No Picons to Update Found')
            return

        self.InitArray()

        for iIndex,dParams in enumerate(aParams):
            self.SetParamVars(iIndex=iIndex, dParams=dParams)

        self.aActions = Globals.oEvents.CreateSimpleActionList(aActions=[{'name': 'call the script', 'string': 'call SCRIPTACTIONS_CREATETVLOGOS'}])
        Globals.oEvents.ExecuteActionsNewQueue(aActions=self.aActions,oParentWidget=None,uQueueName='TVLOGOS')

    def DownLoadPiconRepository(self,**kwargs):
        self.Init()
        self.InitArray()
        self.ParseArgs(**kwargs)
        self.SetParamVars(iIndex=0,dParams=self.oScript.dParams)
        self.aActions = Globals.oEvents.CreateSimpleActionList(aActions=[{'name': 'call the script', 'string': 'call SCRIPTACTIONS_CREATETVLOGOS'}])
        Globals.oEvents.ExecuteActionsNewQueue(aActions=self.aActions,oParentWidget=None,uQueueName='TVLOGOS')

    def SetParamVars(self,iIndex:int,dParams:dict):
        SetVar(uVarName=f'{self.uArrayName_Dimension1}[{iIndex}]',      oVarValue=dParams['dimension1'])
        SetVar(uVarName=f'{self.uArrayName_Dimension2}[{iIndex}]',      oVarValue=dParams['dimension2'])
        SetVar(uVarName=f'{self.uArrayName_LinkType}[{iIndex}]',        oVarValue=dParams['linktype'])
        SetVar(uVarName=f'{self.uArrayName_Color}[{iIndex}]',           oVarValue=dParams['color'])
        SetVar(uVarName=f'{self.uArrayName_PiconType}[{iIndex}]',       oVarValue=dParams['picontype'])
        SetVar(uVarName=f'{self.uArrayName_RepoType}[{iIndex}]',        oVarValue=dParams['repotype'])

    # noinspection PyMethodMayBeStatic
    def GetPiconGithubFileName(self,*,uRepoType:str,uLinkType:str,uPiconType:str,uDimension1:str,uDimension2:str) -> str:
        uFileName:str = f'*srp-full.{uDimension1}-{uDimension2}.{uRepoType}*{uLinkType}.{uPiconType}'
        return uFileName

    def InitArray(self)->None:
        Var_DelArray(uVarName=self.uArrayName_Dimension1)
        Var_DelArray(uVarName=self.uArrayName_Dimension2)
        Var_DelArray(uVarName=self.uArrayName_LinkType)
        Var_DelArray(uVarName=self.uArrayName_Color)
        Var_DelArray(uVarName=self.uArrayName_PiconType)
        Var_DelArray(uVarName=self.uArrayName_RepoType)

    def LoadGitHubPiconList(self)->bool:

        oDownLoadObject:cDownLoadObject = cDownLoadObject()
        dHeaders:Dict[str,str] = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "Python-API-Client"
        }

        try:
            self.aReleases = Cache.get(self.uCacheName, self.uCacheKeyAssets)
            if self.aReleases is None:
                oDownLoadObject.dPars['Url'] = self.uGitHubUrl
                oDownLoadObject.dPars['Finalize'] = ''
                oDownLoadObject.dPars['PrettyName'] = "Github List"
                if not self.oDownloader.LoadSingleResource(vRef=oDownLoadObject, dHeaders=dHeaders):
                    return False
                self.aReleases=self.oDownloader.vResult
                Cache.append(self.uCacheName, self.uCacheKeyAssets, self.aReleases)
            if not self.aReleases:
                Logger.error(f'No picon releases found at {self.uGitHubUrl}')
                return False
            # The first element is the actual release, we use the release before by purpose
            self.dPiconListComplete = self.aReleases[1]
            self.aPiconListComplete = self.dPiconListComplete.get("assets", [])
            Logger.debug(f'Found {len(self.aPiconListComplete)} picon releases')
            if len(self.aPiconListComplete)==0:
                Logger.error(f'No picon releases found at {self.uGitHubUrl}')
                return False
            return True
        except Exception as e:
            Logger.error(f'Error occured by fetching API-Data: {e}')
            return False

    def LoadSRPIndex(self)->bool:
        uLine:str
        oDownLoadObject:cDownLoadObject = cDownLoadObject()
        try:
            bFlag:Union[bool,None] = Cache.get(self.uCacheName,self.uCacheKeySRP)
            if not bFlag:
                #download srp index
                self.oFnSRPIndex = cFileName(Globals.oPathTmp)+"srp.index"
                oDownLoadObject.dPars['Url'] = "https://github.com/picons/picons/raw/refs/heads/master/build-source/srp.index"
                oDownLoadObject.dPars['Type'] = 'srp.index'
                oDownLoadObject.dPars['Dest'] = str(self.oFnSRPIndex)
                oDownLoadObject.dPars['Finalize'] = ''
                oDownLoadObject.dPars['PrettyName'] = "SAT Matching File (srp.index)"
                if not self.oDownloader.LoadSingleResource(vRef=oDownLoadObject):
                    return False
                Cache.append(self.uCacheName,self.uCacheKeySRP, True)
                self.dSRPIndex.clear()
                oFile=open(str(self.oFnSRPIndex), "r", encoding="utf-8")
                for uLine in oFile:
                    if "=" in uLine:
                        uKey, uVal = uLine.split("=", 1)
                        self.dSRPIndex[uKey.strip().upper()] = uVal.strip()
        except Exception as e:
            Logger.error(f'Error occured by downloading srp.index: {e}')
        return False

    def FindPiconFile(self,uDownLoadFile:str) -> Dict:
        for aReleases in self.aReleases:
            self.dPiconListComplete = aReleases
            self.aPiconListComplete = self.dPiconListComplete.get("assets", [])
            for dAsset in self.aPiconListComplete:
                if MatchWildCard(uValue=dAsset["name"], uMatchWithWildCard=uDownLoadFile):
                    return dAsset
        return {}


    def LoadPiconFile(self,*,uRepoType:str,uLinkType:str,uPiconType:str,uDimension1:str,uDimension2:str) -> bool:

        dAsset:Dict
        dTargetAsset:Dict = {}
        uDownLoadFile:str
        oDownLoadObject:cDownLoadObject = cDownLoadObject()
        oProgressBar: Optional[cProgressBar] = None

        try:

            if len(self.aPiconListComplete) ==0:
                if not self.LoadGitHubPiconList():
                    return False

            uDownLoadFile=self.GetPiconGithubFileName(uRepoType=uRepoType, uLinkType=uLinkType, uPiconType=uPiconType, uDimension1=uDimension1, uDimension2=uDimension2)
            dTargetAsset:Dict = self.FindPiconFile(uDownLoadFile=uDownLoadFile)

            if not dTargetAsset:
                Logger.error(f'The Picon File {uDownLoadFile} couldn\'t be found in the current release')
                Logger.error('Available Files are:')
                for dAsset in self.aPiconListComplete:
                    Logger.error(f'- {dAsset["name"]}')
                return False
            self.oScript.dParams['sourcefile'] = dTargetAsset['name']
            SetVar(uVarName=self.uVarNameFile,oVarValue=dTargetAsset["name"])
            #download assets (picons)
            self.oFnPicons = cFileName(Globals.oPathTmp)+dTargetAsset['name']
            self.uPiconUrl = dTargetAsset["browser_download_url"]
            oDownLoadObject.dPars['Url'] = self.uPiconUrl
            oDownLoadObject.dPars['Type'] = 'TV Logo'
            oDownLoadObject.dPars['Dest'] = str(self.oFnPicons)
            oDownLoadObject.dPars['Finalize'] = ''
            oDownLoadObject.dPars['PrettyName'] = "TV Logo picons"

            if Globals.oEvents.aProgressBars:
                oProgressBar=Globals.oEvents.aProgressBars[-1]

            ScreenUpdateWorker(pFunction=self.oDownloader.LoadSingleResource,oProgressBar=oProgressBar,vRef=oDownLoadObject)
            return True

        except Exception as e:
            Logger.error(f'Error occured by downloading github picon file: {e}')
            return False

        return True


    def DownLoadPicons(self, **kwargs)->bool:
        try:
            self.ParseArgs(**kwargs)
            if not self.LoadPiconFile(uDimension1=self.oScript.dParams['dimension1'], uDimension2=self.oScript.dParams['dimension2'], uLinkType=self.oScript.dParams['linktype'], uRepoType=self.oScript.dParams['color'], uPiconType=self.oScript.dParams['picontype']):
                raise ValueError("Loadfile failed")
            return True
        except Exception as e:
            self.oScript.ShowError(uMsg='Cant download picons',uParConfigName=self.oScript.uConfigName,oException=e)

        return False

    def ParseArgs(self,**kwargs):

        if 'commandparameter' in kwargs:
            self.oScript.dParams = kwargs['commandparameter']
        else:
            self.oScript.dParams = kwargs

        for uKey in self.oScript.dParams:
            self.oScript.dParams[uKey] = ReplaceVars(self.oScript.dParams[uKey])

        if not "filter" in self.oScript.dParams:
            self.oScript.dParams["filter"] = self.oScript.oSetting.aIniSettings.uSatSources
        return


    def UntarPicons(self):
        oProgressBar: Optional[cProgressBar] = None

        try:
            if len(Globals.oEvents.aProgressBars)>0:
                oProgressBar = Globals.oEvents.aProgressBars[-1]
            self.oPathSources = Globals.oPathTmp + 'tvlogos-src'
            if not self.oPathSources.Exists():
                self.oPathSources.Create()
            oTarFile = cTarFile().ImportFullPath(uFnFullName=str(self.oFnPicons))
            self.oScript.ShowDebug(uMsg=f'Untar: {oTarFile} to {self.oPathSources}')
            oTarFile.UnTar(oPath=self.oPathSources, oProgressBar=oProgressBar, bDeleteTargetFolder=True, bDeleteSourceAfter=True)
        except Exception as e:
            self.oScript.ShowError(uMsg='Cant extract picons',uParConfigName=self.oScript.uConfigName,oException=e)

    def ClusterAndCopyPicons(self,**kwargs) -> None:

        oProgressBar: cProgressBar
        try:
            self.ParseArgs(**kwargs)
            if len(Globals.oEvents.aProgressBars)>0:
                oProgressBar = Globals.oEvents.aProgressBars[-1]
            else:
                oProgressBar = cProgressBar()
            ScreenUpdateWorker(pFunction=ClusterAndCopyPicons,oPicons=self,oProgressBar=oProgressBar)
            return
        except Exception as e:
            self.oScript.ShowError(uMsg='Cant copy picons',uParConfigName=self.oScript.uConfigName,oException=e)

    def GetRealName(self,uReference):

        uCleanRef:str
        uCleanRef = uReference.replace(":", "_").upper()
        uUniqueRef:str
        aParts:List

        aParts =uCleanRef.split("_")
        if len(aParts) >= 7:
            uUniqueRef = "_".join(aParts[3:7])
        else:
            uUniqueRef = uCleanRef
        return self.dSRPIndex.get(uUniqueRef,'')


    def GetSatelliteName(self,uFilename:str)-> {}:

        iNamespace: int
        uNamespace: str
        uPos: str
        iOrbPos: int
        iCalculated_Degree:int
        dRet:Dict = {}
        uSource:str
        fDegrees: float
        uHex:str

        try:
            aBlocks: List = uFilename.split('_')

            if len(aBlocks) < 7:
                return dRet

            uNamespace = aBlocks[6].zfill(8).upper()

            # first get all specials (cable, IPTV, etc)
            for aItem in self.aNonSat:
                if len(aItem[0]) > 4:
                    if aItem[0] in uFilename:
                        uSource = self.dReceiveModes2.get(aItem[1], '')
                        dRet['source'] = uSource
                        return dRet
                else:
                    if uNamespace.startswith(aItem[0]):
                        uSource = self.dReceiveModes2.get(aItem[1], '')
                        dRet['source'] = uSource
                        return dRet

            # Calculate position/Frequency from the name space
            iNamespace = int(uNamespace.zfill(8), 16)
            iOrbPos = iNamespace >> 16
            if iOrbPos > 1800:
                fDegrees = round((iOrbPos - 3600) / 10.0, 1)
            else:
                uHex = f"{iOrbPos:04X}"
                # withot characters A-F iot is a  BCD (eG:. 0192 or 0208)
                if not any(c in uHex for c in "ABCDEF"):
                    # BCD zu Dezimal konvertieren (0x0192 wird zu 192)
                    iDecFromBcd = int(uHex)
                    fDegrees = round(iDecFromBcd / 10.0, 1)
                else:
                    # Wenn es echtes HEX ist (wie 0x01A4):
                    # Enigma2 nutzt hier oft die oberen 8 Bit für die Gradzahl, wenn das BCD-Flag fehlt
                    iPureDegrees = iOrbPos >> 4  # 0x01A4 >> 4 = 0x01A (dezimal 26)
                    fDegrees = float(iPureDegrees)


            if uSource := self.dReceiveModes2.get(iOrbPos,''):
                dRet['source']=uSource
                return dRet

            iCalculated_Degree= int(fDegrees*10)
            if uSource := self.dReceiveModes2.get(iCalculated_Degree):
                dRet['source']=uSource
                return dRet

            # still not found, so use block 6 as a direct frequency
            if aBlocks[5].endswith("E") or aBlocks[5].endswith("W"):
                if aBlocks[5].endswith("E"):
                    iCalculated_Degree=int(aBlocks[5][:-1])*10
                else:
                    iCalculated_Degree=int(aBlocks[5][:-1])*-10
                if uSource := self.dReceiveModes2.get(iCalculated_Degree):
                    dRet['source']=uSource
                    return dRet

            Logger.error(f'Unknown Sat for {uFilename}:')
            return {}

        except Exception as e:
            Logger.error(f'Unknown Sat/Error for {uFilename}: -> {e}')
            return {}


# noinspection PyUnusedLocal
def ClearImageCache(*largs) -> None:
    """
    Clears the kivy image caches, so that refreshed logo files (same file names) are loaded again
    Called by the clock (main thread), as the picons are created by a worker
    """
    Cache.remove('kv.image')
    Cache.remove('kv.texture')
    Logger.debug('Create TV-Logos: Kivy image cache cleared')

def ClusterAndCopyPicons(oProgressBar: cProgressBar, uVarFlagName: str, pUpate_Screen: Callable, oPicons:cPicons) -> bool:

    """
    Important: This funtion should be called from an action!

    :param oProgressBar:
    :param uVarFlagName:
    :param pUpate_Progress:
    :param pUpdate_Message:
    :param oPicons:
    :return:
    """

    uFileCore: str
    oPathDest: cPath
    aSourceIcons:List[str]
    dPicons: OrderedDict[str, str] = OrderedDict()
    dPicons2: OrderedDict[str, str] = OrderedDict()
    uFnSource:str
    uReference:str
    uRealName:str
    dFolderTarget: Dict[str, str] = {}
    dPiconRefs: Dict = {}

    iTotal:int
    iIndex:int
    fIntervall = 0.2  # 5-Updates per Scecond
    oNextCall = time() + fIntervall
    uCurrentMessage:str

    oScript=oPicons.oScript
    try:

        if oProgressBar is not None:
            oProgressBar.SaveValues()

        uCurrentMessage = oProgressBar.GetMessage()
        uFileCore = oScript.dParams['repotype']
        aFilter = ToList(oScript.dParams.get('filter', '[All]'))
        if oScript.dParams.get('targetpath') is not None:
            oPathDest = Globals.oPathRoot + oScript.dParams['targetpath'] + (uFileCore)
        else:
            oPathDest = Globals.oPathTVLogos + (uFileCore)

        oScript.ShowDebug(uMsg=f'Create Picons for: {oPathDest}')

        if oProgressBar is not None:
            uCurrentMessage = oProgressBar.GetMessage()
            oProgressBar.Update(0)
            oProgressBar.Update(iCurrent=-1, uTxt=ReplaceVars(f'{uCurrentMessage} -> $lvar(SCRIPT_TOOLS_CREATETVLOGOS_107)'))
            if pUpate_Screen is not None:
                Clock.schedule_once(pUpate_Screen, 0)

        oPathDest.Delete()
        oPathDest.Create()
        oPicons.oFnSRPIndex.Copy(oNewFile=oPathDest)
        oPathDest = oPathDest + 'picons'
        oPathDest.Create()

        if oProgressBar is not None:
            oProgressBar.Update(iCurrent=-1, uTxt=ReplaceVars(f'{uCurrentMessage} -> $lvar(SCRIPT_TOOLS_CREATETVLOGOS_108)'))
            if pUpate_Screen is not None:
                Clock.schedule_once(pUpate_Screen, 0)

        aSourceIcons = oPicons.oPathSources.GetFolderList(bFullPath=True, uFilter="srp-full*")
        oPathSourcesPicons = cPath(aSourceIcons[0])
        aSourceIcons = oPathSourcesPicons.GetFileList(bFullPath=False, bSubDirs=False)
        for uFnSource in aSourceIcons:
            uReference = uFnSource.rsplit('.', 1)[0]
            dPicons[oPicons.GetRealName(uReference)] = uFnSource
            dPicons2[uFnSource] = oPicons.GetRealName(uReference)

        iTotal = len(dPicons2)

        if oProgressBar is not None:
            oProgressBar.SetMax(iTotal)
            oProgressBar.Update(-1,uTxt=ReplaceVars(f'{uCurrentMessage} -> {iTotal}'))
            if pUpate_Screen is not None:
                Clock.schedule_once(pUpate_Screen, 0)

        iPosition:int = 0

        for uFileBase, uRealName in sorted(dPicons2.items(), key=itemgetter(1)):
            iPosition += 1
            oNow = time()
            if uRealName:
                oFnSource = cFileName().ImportFullPath(uFnFullName=str(oPathSourcesPicons + uFileBase))
                uSubFolder = uRealName.upper()[:2]
                uSubFolder = uSubFolder.replace('.', '')
                if uSubFolder[0].isnumeric():
                    uSubFolder = '0-9'
                oPathDestSub = oPathDest + uSubFolder
                if not uSubFolder in dFolderTarget:
                    dFolderTarget[uSubFolder] = uSubFolder
                    oPathDestSub.Create()
                    if oProgressBar is not None:
                        oProgressBar.Update(iCurrent=-1, uTxt=ReplaceVars(f'{uCurrentMessage} -> [{uRealName}->{oPathDestSub.GetBaseFolder()}]'))
                        if pUpate_Screen is not None:
                            Clock.schedule_once(pUpate_Screen, 0)

                dSat:Dict=oPicons.GetSatelliteName(oFnSource.basename_without_extension)
                if 'source' in dSat:
                    uSat = dSat['source']
                    if 'All' in aFilter or uSat in aFilter:
                        oNewFile:cFileName=cFileName().ImportFullPath(uFnFullName=f'{oPathDestSub}/{uRealName}.{oFnSource.extension}')
                        if not oNewFile.Exists():
                            oFnSource.Copy(oNewFile=oNewFile)
                        dSat['filename'] = str(oNewFile).replace(str(Globals.oPathResources), '$var(RESOURCEPATH)')
                        dSat['channelname'] = uRealName
                        uReference = oFnSource.basename_without_extension
                        dPiconRefs[uReference] = dSat
                        dPiconRefs[NormalizeReference(uReference=uReference)] = dSat
                        # this is to have a link from the name to the reference
                        dPiconRefs[uRealName] = uReference
                        oPicons.dIncludedSats[uSat]=True

                if oNow >= oNextCall:
                    if oProgressBar is not None:
                        oProgressBar.Update(iCurrent=iPosition)
                        if pUpate_Screen is not None:
                            Clock.schedule_once(pUpate_Screen, 0)
                    oNextCall = time() + fIntervall

        oTagFile = cFileName(oPathDest.GetParentFolder()) + str(oPicons.oFnPiconDescription)
        oFile = open(str(oTagFile), "w", encoding="utf-8")
        json.dump(oScript.dParams, oFile, indent=4)
        oFile.close()

        oTagFile = cFileName(oPathDest.GetParentFolder()) + oPicons.uFnPiconRefs
        oFile = open(str(oTagFile), "w", encoding="utf-8")
        json.dump(dPiconRefs, oFile, indent=4)
        oFile.close()

        oTagFile = cFileName(oScript.oPathMyCode) + str(oPicons.oFnSatelliteWhiteList)
        oFile = open(str(oTagFile), "w", encoding="utf-8")
        json.dump(list(oPicons.dIncludedSats.keys()), oFile, indent=4)
        oFile.close()

        if oProgressBar is not None:
            oProgressBar.Update(iCurrent=-1, uTxt=ReplaceVars(f'{uCurrentMessage} -> $lvar(SCRIPT_TOOLS_CREATETVLOGOS_109)'))
            oProgressBar.Update(iCurrent=iTotal)
            if pUpate_Screen is not None:
                Clock.schedule_once(pUpate_Screen, 0)

        oPathSourcesPicons.Delete()

        # the logo files keep their names: kivy would show the cached old pictures until restart
        Clock.schedule_once(ClearImageCache, 0)

        if oProgressBar is not None:
            oProgressBar.Update(iCurrent=-1, uTxt=ReplaceVars(f'{uCurrentMessage} ($lvar(830))'))
            oProgressBar.Update(iCurrent=iTotal)
            oProgressBar.RestoreValues()
            if pUpate_Screen is not None:
                Clock.schedule_once(pUpate_Screen, 0)

    except Exception as e:
        Logger.error(f"Error on Moving and Sorting Files:{e}")

    SetVar(uVarName=uVarFlagName, oVarValue='finished')


class cScript(cToolsTemplate):
    """
    WikiDoc:Doc
    WikiDoc:Context:Scripts
    WikiDoc:Page:Scripts-CreateTvLogos
    WikiDoc:TOCTitle:Helper Script to create TV logos
    = Create TV Scripts =

    This is an internal helper script to create the TV Logos

    WikiDoc:End
    """

    def __init__(self):
        super().__init__()
        self.uSubType                       = 'TVLOGOS'
        self.uSortOrder                     = 'auto'
        self.uSettingSection                = 'tools'
        self.uSettingTitle                  = 'Create TV Logos'
        self.uIniFileLocation:str           = 'none'
        self.oPicons:Optional[cPicons]      = None
        self.dParams:Dict                   = {}
        self.uIniFileLocation: str          = 'local'
        self.oSetting                       = None

    def Init(self,uObjectName:str,oFnScript:Union[cFileName,None]=None) -> None:
        """
        Init function for the script

        :param str uObjectName: The name of the script (to be passed to all scripts)
        :param cFileName oFnScript: The file of the script (to be passed to all scripts)
        """
        super().Init(uObjectName= uObjectName, oFnObject=oFnScript)
        self.oSetting = self.GetSettingObjectForConfigName(uConfigName=self.uConfigName)
        if self.oPicons is None:
            self.oPicons = cPicons(self)

    def RunScript(self, *args:List, **kwargs:Dict) -> Union[Dict,None]:
        """ Main Entry point, parses the cmd_type and calls the relevant functions """
        uCmdType:str
        try:
            super().RunScript(*args, **kwargs)
            try:
                if 'cmd_type' in kwargs:
                    uCmdType = kwargs['cmd_type']
                    match uCmdType:
                        case 'updatepicons':                self.oPicons.UpdatePicons()
                        case 'downloadpiconrepository':     self.oPicons.DownLoadPiconRepository(**kwargs)
                        case 'loadsrpindex':                self.oPicons.LoadSRPIndex()
                        case 'untarpicons':                 self.oPicons.UntarPicons()
                        case 'downloadpicons':              self.oPicons.DownLoadPicons(**kwargs)
                        case 'loadgithubpiconlist':         self.oPicons.LoadGitHubPiconList()
                        case 'loadsatellites':              self.oPicons.LoadSatellitesXml()
                        case 'clusterandcopypicons':        self.oPicons.ClusterAndCopyPicons(**kwargs)
                        case _:                             Logger.error(f'Invalid cmd_type: {uCmdType}')
                return None
            except Exception as e:
                self.ShowError(uMsg='Can\'t run TV Load Resources script, invalid parameter', uParConfigName=self.uConfigName, oException=e)
                return {"ret": 1}
        except Exception as e:
            self.ShowError(uMsg='Can\'t run TV Helper script, invalid parameter',uParConfigName=self.uConfigName,oException=e)
        return {"ret":1}

    def UpdatePicons(self,**kwargs):
        self.oPicons.UpdatePicons()


    def Register(self, *args, **kwargs) -> None:
        super().Register(*args, **kwargs)
        Globals.oNotifications.RegisterNotification(uNotification='STARTSCRIPTUPDATEPICONS', fNotifyFunction=self.UpdatePicons,uDescription="Script CreateTVLogos (update Logos")
        oScriptSettingPlugin:cScriptSettingPlugin   = cScriptSettingPlugin()
        oScriptSettingPlugin.uScriptName            = self.uObjectName
        oScriptSettingPlugin.uSettingName           = 'ORCA'
        oScriptSettingPlugin.uSettingPage           = '$lvar(572)'
        oScriptSettingPlugin.uSettingTitle          = '$lvar(SCRIPT_TOOLS_CREATETVLOGOS_4)'
        oScriptSettingPlugin.aSettingJson           = ['{"type": "buttons","title": "$lvar(SCRIPT_TOOLS_CREATETVLOGOS_1)","desc": "$lvar(SCRIPT_TOOLS_CREATETVLOGOS_2)","section": "ORCA","key": "button_notification","buttons":[{"title":"$lvar(SCRIPT_TOOLS_CREATETVLOGOS_3)","id":"button_notification_STARTSCRIPTUPDATEPICONS"}]}']
        Globals.oScripts.RegisterScriptInSetting(uScriptName=self.uObjectName,oScriptSettingPlugin=oScriptSettingPlugin)

    def GetConfigJSON(self) -> Dict:
        dRet:Dict = super().GetConfigJSON()
        dAdd:Dict = {'SatSources': {'type': 'scrolloptions','active':'enabled', 'order':0,  'title': '$lvar(SCRIPT_TOOLS_CREATETVLOGOS_10)', 'desc': '$lvar(SCRIPT_TOOLS_CREATETVLOGOS_11)','key': 'SatSources', 'default':"['All']",'multiselect': '1','options':'tool_createtvlogos_sources[]', 'section': '$var(ObjectConfigSection)'}}
        dRet.update(dAdd)
        return dRet

