# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__             import annotations
import os

from typing                 import Union
from typing                 import List
from typing                 import Dict
from typing                 import Iterable

from xml.etree.ElementTree  import Element
from xml.etree.ElementTree  import SubElement

from kivy.logger            import Logger

from ORCA.ui.ShowErrorPopUp import ShowErrorPopUp
from ORCA.utils.typeconvert import ToUnicode, ToDic
from ORCA.utils.typeconvert import EscapeUnicode
from ORCA.utils.Filesystem  import AdjustPathToOs

from ORCA.utils.FileName    import cFileName
from ORCA.utils.LogError    import LogError
from ORCA.vars.Replace      import ReplaceVars
from ORCA.vars.Access       import SetVar
from ORCA.vars.Actions      import Var_DelArray
from ORCA.utils.XML         import XMLPrettify
from ORCA.utils.Path        import cPath
from ORCA.utils.Wildcard    import MatchWildCard
from ORCA.download.RepManagerEntry import cRepManagerEntry

from ORCA.Globals import Globals

oRepositoryManager:Union[cRepositoryManager,None] = None

def RepositoryManager(oPathRepSource:cPath, uTarget:str='FTP') -> None:
    """ starts RepositoryManager, we make it global to avoid wrong garbage collection """
    global oRepositoryManager
    oRepositoryManager=cRepositoryManager(oPathRepSource=oPathRepSource,uTarget=uTarget)
    oRepositoryManager.CollectAndUpload()

def RepositoryManagerRefreshPicons(oPathRepSource:cPath, uTarget:str='FTP') -> None:
    """ starts RepositoryManager, we make it global to avoid wrong garbage collection """
    global oRepositoryManager
    oRepositoryManager=cRepositoryManager(oPathRepSource=oPathRepSource,uTarget=uTarget)
    oRepositoryManager.CollectAndDownloadPicons()
    oRepositoryManager.CollectAndUploadPicons()

def CreateRepVarArray(uBaseLocalDir:str) -> None:
    global oRepositoryManager
    if oRepositoryManager:
        oRepositoryManager.CreateRepVarArray(uBaseLocalDir)

class cRepositoryManager:
    """ The Main repository manager class, which uploads all reps to the cloud """
    def __init__(self,oPathRepSource,uTarget='FTP') -> None:
        super(cRepositoryManager, self).__init__()
        self.aFiles:List[str]                           = []
        self.aRepManagerEntries:List[cRepManagerEntry]  = []
        self.aZipFiles:List[Dict]                       = []
        self.oPathRepSource:cPath                       = oPathRepSource
        self.uTarget:str                                = uTarget
        self.oPath:cPath                                = Globals.oPathTmp + 'RepManager'
        uArrayRootName:str                              = "CREATETVPICONS_ARRAY_"
        self.uArrayName_Dimension1                      = uArrayRootName+"DIMENSION1"
        self.uArrayName_Dimension2                      = uArrayRootName+"DIMENSION2"
        self.uArrayName_LinkType                        = uArrayRootName+"LINKTYPE"
        self.uArrayName_Color                           = uArrayRootName+"COLOR"
        self.uArrayName_PiconType                       = uArrayRootName + "PICONTYPE"
        self.uArrayName_RepoType                        = uArrayRootName + "REPOTYPE"

    def CollectAndUpload(self) -> None:
        """ Collects all Reps and uploads them """
        try:
            self.aRepManagerEntries.clear()
            self.oPath.Delete()
            self.GetOthers()
            self.GetCodesets()
            self.GetDefinitions()
            self.GetSkins()
            self.GetInterfaces()
            self.GetLanguages()
            self.GetSounds()
            self.GetScripts()
            self.GetWizardTemplates()
            self.GetFonts()
            self.CreateRepository()
        except Exception as e:
            uMsg=LogError(uMsg='Critical failure on Repository Manager ...' ,oException=e)
            ShowErrorPopUp(uMessage=uMsg)

    def CollectAndUploadPicons(self) -> None:
        """ Collects all Reps and uploads them """
        try:
            self.aRepManagerEntries.clear()
            self.oPath.Delete()
            self.GetOthers(uFilter='*TV Logo Pack*(ORCA)*',bDoNotUpdateRepositoryXML=True)
            self.CreateRepository()
        except Exception as e:
            uMsg=LogError(uMsg='Critical failure on Repository Manager (Refresh CollectAndUploadPicons) ...' ,oException=e)
            ShowErrorPopUp(uMessage=uMsg)


    def CollectAndUploadTest(self) -> None:
        """ Collects all Reps and uploads them """
        try:
            self.aRepManagerEntries.clear()
            self.oPath.Delete()
            self.GetSounds()
            self.CreateRepository()
        except Exception as e:
            uMsg=LogError(uMsg='Critical failure on Repository Manager (Test) ...' ,oException=e)
            ShowErrorPopUp(uMessage=uMsg)


    def CollectAndDownloadPicons(self) -> None:
        """ Collects all Reps and uploads them """
        try:
            self.aRepManagerEntries.clear()
            self.oPath.Delete()
            self.GetOthers(uFilter='*TV Logo Pack*(Online)*',bDoNotUpdateRepositoryXML=True)

            Var_DelArray(uVarName=self.uArrayName_Dimension1)
            Var_DelArray(uVarName=self.uArrayName_Dimension2)
            Var_DelArray(uVarName=self.uArrayName_LinkType)
            Var_DelArray(uVarName=self.uArrayName_Color)
            Var_DelArray(uVarName=self.uArrayName_PiconType)
            Var_DelArray(uVarName=self.uArrayName_RepoType)

            oRepManagerEntry:cRepManagerEntry

            for iIndex, oRepManagerEntry in enumerate(self.aRepManagerEntries):
                SetVar(uVarName=f'{self.uArrayName_Dimension1}[{iIndex}]', oVarValue=ToDic(oRepManagerEntry.oRepEntry.aSources[0].uSourceFile)['commandparameter']['dimension1'])
                SetVar(uVarName=f'{self.uArrayName_Dimension2}[{iIndex}]', oVarValue=ToDic(oRepManagerEntry.oRepEntry.aSources[0].uSourceFile)['commandparameter']['dimension2'])
                SetVar(uVarName=f'{self.uArrayName_LinkType}[{iIndex}]', oVarValue=ToDic(oRepManagerEntry.oRepEntry.aSources[0].uSourceFile)['commandparameter']['linktype'])
                SetVar(uVarName=f'{self.uArrayName_Color}[{iIndex}]', oVarValue=ToDic(oRepManagerEntry.oRepEntry.aSources[0].uSourceFile)['commandparameter']['color'])
                SetVar(uVarName=f'{self.uArrayName_PiconType}[{iIndex}]', oVarValue=ToDic(oRepManagerEntry.oRepEntry.aSources[0].uSourceFile)['commandparameter']['picontype'])
                SetVar(uVarName=f'{self.uArrayName_RepoType}[{iIndex}]', oVarValue=ToDic(oRepManagerEntry.oRepEntry.aSources[0].uSourceFile)['commandparameter']['repotype'])

            self.aActions = Globals.oEvents.CreateSimpleActionList(aActions=[{'name': 'call the script', 'string': 'call SCRIPTACTIONS_CREATETVLOGOS'}])
            Globals.oEvents.ExecuteActionsNewQueue(aActions=self.aActions,oParentWidget=None,uQueueName='TVLOGOS')

        except Exception as e:
            uMsg=LogError(uMsg='Critical failure on Repository Manager (CollectAndDownloadPicons) ...' ,oException=e)
            ShowErrorPopUp(uMessage=uMsg)


    def _CollectEntries(self, *, uWhat: str, aFileNames: Iterable, uRepType: str, uRepDescription: str, bFromSource: bool = False, uFilter: str = '',  bSaveXML: bool = True) -> None:
        """ Generic collector: parses all given files and saves the repository xml """
        del self.aRepManagerEntries[:]
        for oFn in aFileNames:
            oRepManagerEntry: cRepManagerEntry = cRepManagerEntry(oFileName=oFn)
            bParsed: bool = oRepManagerEntry.ParseFromSourceFile() if bFromSource else oRepManagerEntry.ParseFromXML()
            if not bParsed:
                Logger.warning(f'{uWhat} not ready for Repository Manager, skipped: {oFn}')
                continue
            if oRepManagerEntry.oRepEntry.bSkip:
                continue
            if uFilter and not MatchWildCard(uValue=oRepManagerEntry.oRepEntry.uName, uMatchWithWildCard=uFilter):
                continue
            self.aRepManagerEntries.append(oRepManagerEntry)
        self.SaveRepositoryXML(uRepType, uRepDescription,bSaveXML=bSaveXML)

    def GetOthers(self, uFilter: str = '', bDoNotUpdateRepositoryXML: bool = False) -> None:
        """ Gets all others reps """
        aFiles = (self.oPathRepSource + 'repositories/orca-remote/repositories/others').GetFileList(bSubDirs=False, bFullPath=True, uFilter='*.xml')
        self._CollectEntries(uWhat='Resource', aFileNames=aFiles, uRepType='others', uRepDescription='Various ORCA resources', uFilter=uFilter, bSaveXML=not bDoNotUpdateRepositoryXML)

    def GetFonts(self) -> None:
        """ Gets all fonts reps """
        aFiles = [cFileName(cPath(uFolder)) + 'fonts.xml' for uFolder in Globals.oPathFonts.GetFolderList(bFullPath=True)]
        self._CollectEntries(uWhat='Font', aFileNames=aFiles, uRepType='fonts', uRepDescription='Font Resources')

    def GetCodesets(self) -> None:
        """ Gets all codeset reps """
        aFiles = [uFn for uFn in Globals.oPathCodesets.GetFileList(bSubDirs=True, bFullPath=True) if uFn.lower().endswith('.xml')]
        self._CollectEntries(uWhat='Codeset', aFileNames=aFiles, uRepType='codesets', uRepDescription='Orca Genuine Codesets')

    def GetSounds(self) -> None:
        """ Gets all sounds reps """
        aFiles = [cFileName(Globals.oPathSoundsRoot + uSound) + 'sounds.xml' for uSound in Globals.oSound.aSoundsList]
        self._CollectEntries(uWhat='Soundset', aFileNames=aFiles, uRepType='sounds', uRepDescription='Orca Genuine Sounds')

    def GetDefinitions(self) -> None:
        """ Gets all definition reps """
        aFiles = [cFileName().ImportFullPath(uFnFullName=f'{Globals.oPathRoot}/definitions/{uName}/definition.xml') for uName in Globals.aDefinitionList]
        self._CollectEntries(uWhat='Definition', aFileNames=aFiles, uRepType='definitions', uRepDescription='Orca Genuine Definitions')

    def GetLanguages(self) -> None:
        """ Gets all Language reps """
        aFiles = [cFileName().ImportFullPath(uFnFullName=f'{Globals.oPathRoot}/languages/{uName}/strings.xml') for uName in Globals.aLanguageList]
        self._CollectEntries(uWhat='Language', aFileNames=aFiles, uRepType='languages', uRepDescription='Orca Genuine Language Files')

    def GetInterfaces(self) -> None:
        """ Gets all interface reps """
        aFiles = [cFileName().ImportFullPath(uFnFullName=f'{Globals.oPathRoot}/interfaces/{uName}/interface.py') for uName in Globals.oInterFaces.aObjectNameList]
        self._CollectEntries(uWhat='Interface', aFileNames=aFiles, uRepType='interfaces', uRepDescription='Orca Genuine Interfaces', bFromSource=True)

    def GetScripts(self) -> None:
        """ Gets all scripts reps """
        aFiles = [cFileName(uPath) + 'script.py' for uPath in Globals.oScripts.dScriptPathList.values()]
        self._CollectEntries(uWhat='Script', aFileNames=aFiles, uRepType='scripts', uRepDescription='Orca Genuine Scripts', bFromSource=True)

    def GetSkins(self) -> None:
        """ Gets all skins reps """
        aFiles = [cFileName().ImportFullPath(uFnFullName=f'{Globals.oPathRoot}/skins/{uName}/skin.xml') for uName in Globals.aSkinList]
        self._CollectEntries(uWhat='Skin', aFileNames=aFiles, uRepType='skins', uRepDescription='Orca Genuine Skins')

    def GetWizardTemplates(self) -> None:
        """ Gets all wizard reps """
        aFiles: List[cFileName] = []
        for uDirName in (Globals.oPathRoot + 'wizard templates').GetFolderList():
            for uDirSub in (Globals.oPathRoot + f'wizard templates/{uDirName}').GetFolderList():
                aFiles.append(cFileName(Globals.oPathRoot + f'wizard templates/{uDirName}/{uDirSub}') + f'{uDirSub}.xml')
        self._CollectEntries(uWhat='Wizard Template', aFileNames=aFiles, uRepType='wizard templates', uRepDescription='Wizard Templates')


    def SaveRepositoryXML(self,uType:str,uDescription:str,bSaveXML: bool = True) -> None:
        """ Saves the main repository directory xml """

        oVal:Element
        uContent:str
        uRoot:str

        oPath:cPath= Globals.oPathTmp + "RepManager"
        oPath.Create()
        oPath=oPath+"repositories"
        oPath.Create()
        oPath=oPath+uType
        oPath.Create()
        oFnXml:cFileName=cFileName(oPath) +'repository.xml'

        oXMLRoot:Element    = Element('repository')
        oVal                = SubElement(oXMLRoot,'version')
        oVal.text           = '1.00'
        oVal                = SubElement(oXMLRoot,'type')
        oVal.text           = uType
        oVal                = SubElement(oXMLRoot,'description')
        oVal.text           = uDescription

        oXMLEntries:Element = SubElement(oXMLRoot,'entries')

        for oEntry in self.aRepManagerEntries:
            Logger.debug (f'Saving Repository-Entry [{oEntry.oFnEntry}]')

            oEntry.oRepEntry.WriteToXMLNode(oXMLNode=oXMLEntries)
            for oSource in oEntry.oRepEntry.aSources:
                if oSource.uLocal:
                    bZipParentDir:bool = cPath.CheckIsDir(uCheckName=oSource.uLocal)
                    # Create according Zip
                    if bZipParentDir:
                        uUpper:str          = os.path.basename(oSource.uSourceFile)
                        uFinalPath:str      = uType
                        oDest:cFileName     = cFileName().ImportFullPath(uFnFullName=f'{Globals.oPathTmp}/RepManager/repositories/{uFinalPath}/{uUpper}')
                        uUpper1:str         = os.path.split(os.path.abspath(oSource.uLocal))[0]
                        uRoot               = AdjustPathToOs(uPath=ReplaceVars(uUpper1)+'/')
                        self.aZipFiles.append({'filename':oSource.uLocal,'dstfilename':str(oDest), 'removepath':uRoot, 'skipfiles':ToUnicode(oEntry.oRepEntry.aSkipFileNames)})
                    else:
                        uDest:str = AdjustPathToOs(uPath=f'{Globals.oPathTmp}/RepManager/repositories/{uType}/{os.path.splitext(os.path.basename(oSource.uLocal))[0]}.zip')
                        uRoot = AdjustPathToOs(uPath=str(Globals.oPathRoot) + "/" + oSource.uTargetPath)
                        self.aZipFiles.append({'filename':oSource.uLocal,'dstfilename':uDest, 'removepath':uRoot})

        if bSaveXML:
            oFSFile     = open(str(oFnXml), 'w')
            uContent    = XMLPrettify(oElem=oXMLRoot)
            uContent    = ReplaceVars(uContent)
            oFSFile.write(EscapeUnicode(uContent))
            oFSFile.close()

    def CreateRepository(self) -> None:
        self.CreateZipVarArray()
        if self.uTarget=="FTP":
            SetVar(uVarName="REPMAN_BASELOCALDIR", oVarValue=str(Globals.oPathTmp + "RepManager"))
            Globals.oTheScreen.AddActionToQueue(aActions=[{'string': 'call Create Repository FTP'}])
        else:
            SetVar(uVarName="REPMAN_BASELOCALDIR", oVarValue=str((Globals.oPathTmp + "RepManager")+"Repositories"))
            Globals.oTheScreen.AddActionToQueue(aActions=[{'string': 'call Create Repository GITHUB'}])
        return

    def CreateZipVarArray(self) -> None:

        SetVar(uVarName='REPMAN_ZIPCNTFILES',  oVarValue= str(len(self.aZipFiles)))
        Var_DelArray('REPMAN_ZIPSOUREFILENAMES[]')
        Var_DelArray('REPMAN_ZIPDESTFILENAMES[]')
        Var_DelArray('REPMAN_ZIPREMOVEPATH[]')
        Var_DelArray('REPMAN_ZIPSKIPFILES[]')
        Var_DelArray('REPMAN_ZIPTYPE[]')

        i: int
        for i, dZipFile in enumerate(self.aZipFiles):
            SetVar(uVarName=f'REPMAN_ZIPSOURCEFILENAMES[{i}]', oVarValue=dZipFile['filename'])
            SetVar(uVarName=f'REPMAN_ZIPDESTFILENAMES[{i}]', oVarValue=dZipFile['dstfilename'])
            SetVar(uVarName=f'REPMAN_ZIPREMOVEPATH[{i}]', oVarValue=dZipFile['removepath'])

            uSkipFiles: str = dZipFile.get('skipfiles')
            if uSkipFiles is not None:
                SetVar(uVarName=f'REPMAN_ZIPSKIPFILES[{i}]', oVarValue=uSkipFiles)
                SetVar(uVarName=f'REPMAN_ZIPTYPE[{i}]', oVarValue='folder')
            else:
                SetVar(uVarName=f'REPMAN_ZIPTYPE[{i}]', oVarValue='file')

    # noinspection PyMethodMayBeStatic
    def CreateRepVarArray(self,uBaseLocalDir:str) -> None:
        aLocalFiles:List[str] = cPath(uBaseLocalDir).GetFileList(bSubDirs=True, bFullPath=True)
        SetVar(uVarName='REPMAN_LOCALBASENAME', oVarValue=uBaseLocalDir)
        SetVar(uVarName='REPMAN_CNTFILES',      oVarValue= str(len(aLocalFiles)))
        Var_DelArray('REPMAN_LOCALFILENAMES[]')

        i: int
        for i, uLocalFile in enumerate(aLocalFiles):
            SetVar(uVarName=f'REPMAN_LOCALFILENAMES[{i}]', oVarValue=uLocalFile)

