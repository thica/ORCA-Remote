# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                     import Dict
from typing                     import List

from xml.etree.ElementTree      import Element
from xml.etree.ElementTree  import SubElement

from ORCA.utils.XML             import GetXMLTextAttribute
from ORCA.utils.XML             import GetXMLTextValue

__all__ = ['cRepDescription']

class cRepDescription:
    """
    sub class which is an representation of the descriptions part the repository xml tree for the different languages
    loads and writes the xml node
    """
    def __init__(self):
        self.dDescriptions:Dict[str]={'English': ''}

    def ParseFromXMLNode(self,*,oXMLEntry:Element) -> None:
        """ Parses an xms string into object vars """
        oXMLDescriptions:List[Element] = oXMLEntry.findall('description')
        for oXMLDescription in oXMLDescriptions:
            uLanguage:str = GetXMLTextAttribute(oXMLNode=oXMLDescription,uTag='language',bMandatory=False,vDefault='English')
            self.dDescriptions[uLanguage]=GetXMLTextValue(oXMLNode=oXMLDescription, uTag='', bMandatory=False, vDefault='')

    def WriteToXMLNode(self,*,oXMLNode:Element) -> None:
        """ writes object vars to an xml node """
        for uKey in self.dDescriptions:
            oVal:Element = SubElement(oXMLNode,'description')
            oVal.text = self.dDescriptions[uKey]
            oVal.set('language', uKey)
