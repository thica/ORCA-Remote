# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from xml.etree.ElementTree      import Element
from xml.etree.ElementTree      import SubElement

from ORCA.utils.XML             import GetXMLTextValue

__all__ = ['cRepDependency']


class cRepDependency:
    """
    sub class which is an representation of the dependency part the repository xml tree
    loads and writes the xml node
    """
    def __init__(self):
        self.uType:str           = ''
        self.uName:str           = ''
    def ParseFromXMLNode(self,*,oXMLNode:Element) -> None:
        """ Parses an xms string into object vars """
        self.uType = GetXMLTextValue(oXMLNode=oXMLNode,uTag='type',bMandatory=True,vDefault='')
        self.uName = GetXMLTextValue(oXMLNode=oXMLNode,uTag='name',bMandatory=True,vDefault='')

    def WriteToXMLNode(self,*,oXMLNode:Element) -> None:
        """ writes object vars to a xml node """
        oVal:Element
        oXMLSource:Element

        oXMLSource = SubElement(oXMLNode,'dependency')
        oVal       = SubElement(oXMLSource,'type')
        oVal.text  = self.uType
        oVal       = SubElement(oXMLSource,'name')
        oVal.text  = self.uName
