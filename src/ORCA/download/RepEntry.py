# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                       import List
from typing                       import Optional
from xml.etree.ElementTree        import Element
from xml.etree.ElementTree        import SubElement
from ORCA.vars.Replace            import ReplaceVars
from ORCA.utils.XML               import GetXMLTextValue
from ORCA.utils.XML               import GetXMLBoolValue
from ORCA.utils.Path              import cPath
from ORCA.utils.typeconvert       import ToIntVersion
from ORCA.utils.LogError          import LogError
from ORCA.download.RepDependency  import cRepDependency
from ORCA.download.RepSkipFile    import cRepSkipFile
from ORCA.download.RepDescription import cRepDescription
from ORCA.download.RepSource      import cRepSource


__all__ = ['cRepEntry']

class cRepEntry:
    """
    sub class which is an representation of the repositories entry part the repository xml tree
    loads and writes the xml node
    """
    def __init__(self):
        self.aDependencies:List[cRepDependency]     = []
        self.aSkipFileNames:List[str]               = []
        self.aSkipFiles:List[cRepSkipFile]          = []
        self.aSources:List[cRepSource]              = []
        self.bSkip:bool                             = False
        self.iMinOrcaVersion:int                    = 0
        self.iVersion:int                           = 0
        self.oDescriptions:cRepDescription          = cRepDescription()
        self.uAuthor:str                            = ''
        self.uDescription:str                       = ''
        self.uMinOrcaVersion:str                    = ''
        self.uName:str                              = 'Error'
        self.oPath:Optional[cPath]                  = None
        self.uRepType:str                           = ''
        # the (unreplaced) url of the repository source, which provides this entry
        self.uSource:str                            = ''
        self.uUrl:str                               = ''
        self.uVersion:str                           = ''

    def __repr__(self) -> str:
        return repr(self.uName)

    def ParseFromXMLNode(self,*,oXMLEntry:Element) -> None:
        """ Parses an xms string into object vars """

        oXMLSources:Element
        oXMLDependencies:Element
        oXMLSkipFiles:Element

        self.uName          = GetXMLTextValue(oXMLNode=oXMLEntry,uTag='name',          bMandatory=True, vDefault='Error')
        self.uAuthor        = GetXMLTextValue(oXMLNode=oXMLEntry,uTag='author',        bMandatory=False,vDefault='unknown')
        self.uVersion       = GetXMLTextValue(oXMLNode=oXMLEntry,uTag='version',       bMandatory=False,vDefault='0.0.0')
        self.uMinOrcaVersion= GetXMLTextValue(oXMLNode=oXMLEntry,uTag='minorcaversion',bMandatory=False,vDefault='1.1.0')
        self.bSkip          = GetXMLBoolValue(oXMLNode=oXMLEntry,uTag='skip',          bMandatory=False,bDefault=False)
        try:
            self.iVersion = ToIntVersion(self.uVersion)
        except ValueError as e:
            LogError(uMsg=f'Repository entry [{self.uName}]: Invalid version, using 0:', oException=e)
            self.iVersion = 0
        try:
            self.iMinOrcaVersion = ToIntVersion(self.uMinOrcaVersion)
        except ValueError as e:
            LogError(uMsg=f'Repository entry [{self.uName}]: Invalid minorcaversion, using 0:', oException=e)
            self.iMinOrcaVersion = 0
        self.oDescriptions.ParseFromXMLNode(oXMLEntry=oXMLEntry)

        oXMLSources = oXMLEntry.find('sources')
        if not oXMLSources is None:
            for oXMLSource in oXMLSources.findall('source'):
                oSource:cRepSource = cRepSource()
                oSource.ParseFromXMLNode(oXMLNode=oXMLSource)
                self.aSources.append(oSource)

        oXMLDependencies = oXMLEntry.find('dependencies')
        if not oXMLDependencies is None:
            for oXMLDependency in oXMLDependencies.findall('dependency'):
                oRepDependency:cRepDependency=cRepDependency()
                oRepDependency.ParseFromXMLNode(oXMLNode=oXMLDependency)
                # self.aDependencies.append(oRepDependency)
                self.aDependencies.insert(0,oRepDependency)

        oXMLSkipFiles = oXMLEntry.find('skipfiles')
        if not oXMLSkipFiles is None:
            oRepSkipFile:cRepSkipFile = cRepSkipFile()
            for oXMLSkipFile in oXMLSkipFiles.findall('file'):
                oRepSkipFile.ParseFromXMLNode(oXMLNode=oXMLSkipFile)
                oRepSkipFile.uFile=ReplaceVars(oRepSkipFile.uFile)
                self.aSkipFiles.append(oRepSkipFile)
                self.aSkipFileNames.append(oRepSkipFile.uFile)

    def WriteToXMLNode(self,*,oXMLNode:Element) -> None:
        """ writes object vars to an xml node """

        oXMLEntry:Element
        oVal:Element
        oXMLSources:Element
        oXMLDependencies:Element

        oXMLEntry   = SubElement(oXMLNode,'entry')
        oVal        = SubElement(oXMLEntry,'name')
        oVal.text   = self.uName
        self.oDescriptions.WriteToXMLNode(oXMLNode=oXMLEntry)
        oVal        = SubElement(oXMLEntry,'author')
        oVal.text   = self.uAuthor
        oVal        = SubElement(oXMLEntry,'version')
        oVal.text   = self.uVersion
        oVal        = SubElement(oXMLEntry,'minorcaversion')
        oVal.text   = self.uMinOrcaVersion

        oXMLSources = SubElement(oXMLEntry,'sources')
        for oSource in self.aSources:
            oSource.WriteToXMLNode(oXMLNode=oXMLSources)
        oXMLDependencies = SubElement(oXMLEntry,'dependencies')
        for oDependency in self.aDependencies:
            oDependency.WriteToXMLNode(oXMLNode=oXMLDependencies)
        #we do not write skipfiles by purpose

