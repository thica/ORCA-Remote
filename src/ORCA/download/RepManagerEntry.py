# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Union
from typing import cast

from xml.etree.ElementTree  import Element

from kivy.logger            import Logger

from ORCA.ui.ShowErrorPopUp import ShowErrorPopUp
from ORCA.utils.FileName    import cFileName
from ORCA.utils.LogError    import LogError
from ORCA.utils.XML         import LoadXMLFile
from ORCA.utils.XML         import LoadXMLString
from ORCA.download.RepEntry import cRepEntry

class cRepManagerEntry:
    """ Single entry of Repository entry """
    def __init__(self, *,oFileName:Union[str,cFileName]):
        self.oFnEntry:cFileName  = cFileName(oFileName)
        self.oRepEntry:cRepEntry = cRepEntry()

    def ParseFromXML(self,*,vContent:Union[str,Element,None]=None) -> bool:
        """ Parses an xms string into object vars """
        oET_Root: Element
        oNode:Element
        try:
            if vContent is None:
                oET_Root = LoadXMLFile(oFile=self.oFnEntry)
                Logger.debug(f'RepManager: Parsing File: [{self.oFnEntry}]')
            elif isinstance(vContent,Element):
                oET_Root = cast(Element,vContent)
            else:
                oET_Root = LoadXMLString(uXML=cast(str,vContent))

            if not oET_Root is None:
                oNode=oET_Root.find('repositorymanager')
                if not oNode is None:
                    oNode=oNode.find('entry')
                    if not oNode is None:
                        self.oRepEntry.ParseFromXMLNode(oXMLEntry=oNode)
            return self.oRepEntry.uName!='Error'
        except Exception as e:
            ShowErrorPopUp(uMessage=LogError(uMsg=f'Invalid XML Syntax on file {self.oFnEntry}' ,oException=e))
            return False

    def ParseFromSourceFile(self) -> bool:
        """ Parses an xml file into object vars """
        uContent:str=self.oFnEntry.Load()
        #iPos=uContent.find('<root>')
        #iPos2=uContent.find('</root>')
        iPos=uContent.find('<repositorymanager>')
        iPos2=uContent.find('</repositorymanager>')
        if iPos==-1 or iPos2==-1:
            return False
        #uContent=uContent[iPos:iPos2+7]
        uContent='<root>'+uContent[iPos:iPos2+21]+'</root>'

        return self.ParseFromXML(vContent=uContent)

