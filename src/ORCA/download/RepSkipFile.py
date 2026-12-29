# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from xml.etree.ElementTree      import Element
from xml.etree.ElementTree      import SubElement
from ORCA.utils.Filesystem      import AdjustPathToOs

__all__ = ['cRepSkipFile']

class cRepSkipFile:
    """
    sub class which is an representation of the skip files part the repository xml tree
    loads and writes the xml node
    """
    def __init__(self):
        self.uFile:str = ''
    def ParseFromXMLNode(self,*,oXMLNode:Element) -> None:
        """ Parses an xms string into object vars """
        self.uFile:str = AdjustPathToOs(uPath=oXMLNode.text)
    def WriteToXMLNode(self,*,oXMLNode:Element) -> None:
        """ writes object vars to an xml node """
        oVal:Element = SubElement(oXMLNode,'file')
        oVal.text=self.uFile
