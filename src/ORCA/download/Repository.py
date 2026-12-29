# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING
from typing                             import List
from typing                             import Union
from xml.etree.ElementTree              import Element
from xml.etree.ElementTree              import SubElement
from kivy.logger                        import Logger
from kivy.event                         import EventDispatcher
from ORCA.utils.LogError                import LogError
from ORCA.vars.Access                   import SetVar
from ORCA.utils.XML                     import GetXMLTextValue
from ORCA.utils.FileName                import cFileName
from ORCA.utils.Path                    import cPath
from ORCA.Globals import Globals

from ORCA.download.DownloadObject       import cDownLoadObject
from ORCA.download.RepEntry             import cRepEntry
from ORCA.download.LoadOnlineResource   import cLoadOnlineResource

if TYPE_CHECKING:
    from ORCA.action.Events import cEvents
    from ORCA.action.Action import cAction

# Helper class to hold all installed resources like definitions, , etc

class cRepository(EventDispatcher):
    """
    sub class which is a representation of a repostitory
    parses all entries of a repository
    loads and writes the xml node
    collects and holds all different rep types (definititions, codesets,..)
    all tasks for rep downloads are queued
    """
    def __init__(self, *args, **kwargs):
        super(cRepository, self).__init__(*args, **kwargs)
        self.uRepType:str                       = ''
        self.uName:str                          = ''
        self.uDescription:str                   = ''
        self.aRepEntries:List[cRepEntry]        = []
        self.oPath:Union[cPath,None]            = None
        self.uUrl:str                           = ''
        self.uDest:str                          = ''
        self.aDownloads:List                    = []
        self.oDownloader:cLoadOnlineResource    = cLoadOnlineResource(oRepository=self)
        self.bCancel:bool                       = False
        self.uVersion:str                       = ''

    def Init(self):
        """ Inits the Objects """
        del self.aRepEntries[:]
        del self.aDownloads[:]

    def ParseFromXMLNode(self,*,oXMLNode:Element,uSource:str) -> None:
        """ Parses an xml string into object vars, uSource is the (unreplaced) url of the repository source """
        oXMLEntries:Element

        try:
            self.uDescription   = GetXMLTextValue(oXMLNode=oXMLNode,uTag='description',bMandatory=True, vDefault='')
            self.uVersion       = GetXMLTextValue(oXMLNode=oXMLNode,uTag='version',    bMandatory=False,vDefault='unknown')
            self.uRepType       = GetXMLTextValue(oXMLNode=oXMLNode,uTag='type',       bMandatory=False,vDefault='unknown')
            oXMLEntries =  oXMLNode.find('entries')
            if not oXMLEntries is None:
                for oXMLEntry in oXMLEntries.findall('entry'):
                    oRepEntry:cRepEntry=cRepEntry()
                    oRepEntry.ParseFromXMLNode(oXMLEntry=oXMLEntry)
                    if not oRepEntry.bSkip:
                        oRepEntry.uRepType = self.uRepType
                        oRepEntry.uUrl = self.uUrl
                        oRepEntry.uSource = uSource
                        if oRepEntry.iMinOrcaVersion<=Globals.iVersion:
                            self.aRepEntries.append(oRepEntry)
                        else:
                            Logger.warning(f'Skip dependency as it needs a newer ORCA Version, Minimum: {oRepEntry.iMinOrcaVersion:d}, Orca: {Globals.iVersion:d}')
        except Exception as e:
            LogError(uMsg='Can\'t parse repository:'+self.uUrl,oException=e)

    def WriteToXMLNode(self,*,uType:str) -> None:
        """ writes object vars to an xml node """

        oXMLRoot:Element
        oVal:Element

        oXMLRoot    = Element('repository')
        oVal        = SubElement(oXMLRoot,'version')
        oVal.text   = '1.00'
        oVal        = SubElement(oXMLRoot,'type')
        oVal.text   = uType
        oVal        = SubElement(oXMLRoot,'description')
        oVal.text   ='Orca genuine repository'

        oXMLEntries = SubElement(oXMLRoot,'entries')
        for oRepEntry in self.aRepEntries:
            oRepEntry.WriteToXMLNode(oXMLNode=oXMLEntries)

    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def LoadAllSubReps(self,*,uPath:str,uSource:str,aSubReps:List,bDoNotExecute:bool) -> List:
        """ Load all sub reposities (dependencies), uSource is the (unreplaced) url of the repository source """

        Logger.debug('Repository: Request to download repository description: [%s]' % uPath)

        bDoRefresh=False

        if "setting" in Globals.oTheScreen.uCurrentPageName.lower():
            bDoRefresh=True

        oEvents:cEvents                 = Globals.oEvents
        oDownLoadObject:cDownLoadObject = cDownLoadObject()

        aActions:List[cAction] = oEvents.CreateSimpleActionList(aActions=[{'string':'setvar','varname':'DOWNLOADERROR','varvalue':'0'},
                                                                          {'string':'showprogressbar','cmd_type':'new','title':'$lvar(5015)','message':uPath,'max':'100'}])
        for uSubRep in aSubReps:
            uRepType                            = uSubRep[1]
            uRepPrettyName                      = uSubRep[0]
            uUrl                                = f'{uPath}/{uRepType}/repository.xml'
            oDownLoadObject.dPars['Url']        = uUrl
            oDownLoadObject.dPars['Type']       = uRepType
            oDownLoadObject.dPars['Dest']       = str(cFileName(Globals.oPathTmp) + 'download.xml')
            oDownLoadObject.dPars['Finalize']   = 'REPOSITORY XML'
            oDownLoadObject.dPars['PrettyName'] = uRepPrettyName
            oDownLoadObject.dPars['Source']     = uSource

            oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'showprogressbar','cmd_type':'update','message':uUrl,'current':'0'},
                                                                             {'string':'loadresource','resourcereference':oDownLoadObject.ToString(),'condition':'$var(DOWNLOADERROR)==0'}])


        oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'showprogressbar','cmd_type':'close'}])

        if bDoRefresh:
            oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'updatewidget','widgetname':'SettingsDownload'}])

        oEvents.AddToSimpleActionList(aActionList=aActions,aActions=[{'string':'showquestion','title':'$lvar(595)','message':'$lvar(698)','actionyes':'dummy','condition':'$var(DOWNLOADERROR)==1'}])

        #Execute the Queue
        oEvents.ExecuteActionsNewQueue(aActions=aActions,oParentWidget=None,uQueueName='loadallsubreps')

        return aActions

    # noinspection PyMethodMayBeStatic
    def CancelLoading(self):
        """ Set a flag when loading has been cancelled """
        SetVar(uVarName = 'DOWNLOADERROR', oVarValue = '1')


oRepository:cRepository = cRepository()
