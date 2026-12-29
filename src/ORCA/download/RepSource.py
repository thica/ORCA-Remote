# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from xml.etree.ElementTree      import Element
from xml.etree.ElementTree      import SubElement

from ORCA.utils.Filesystem      import AdjustPathToOs
from ORCA.utils.FileName        import cFileName
from ORCA.vars.Replace          import ReplaceVars

from ORCA.utils.XML             import GetXMLTextValue

__all__ = ['cRepSource']


class cRepSource:
    """
    sub class which is an representation of the source part the repository xml tree
    loads and writes the xml node
    """

    def __init__(self):
        self.uSourceFile:str          = ''
        self.uTargetPath:str          = ''
        self.uLocal:str               = ''

    def ParseFromXMLNode(self,*,oXMLNode:Element) -> None:
        """ Parses an xms string into object vars """
        self.uSourceFile = GetXMLTextValue(oXMLNode=oXMLNode,uTag='sourcefile',bMandatory=True,vDefault='')
        self.uTargetPath = GetXMLTextValue(oXMLNode=oXMLNode,uTag='targetpath',bMandatory=True,vDefault='')
        self.uLocal      = AdjustPathToOs(uPath=ReplaceVars(GetXMLTextValue(oXMLNode=oXMLNode,uTag='local',bMandatory=False,vDefault='')))

    def WriteToXMLNode(self,*,oXMLNode:Element) -> None:

        """ writes object vars to an xml node """
        oVal: Element
        oXMLSource:Element = SubElement(oXMLNode,'source')
        oVal               = SubElement(oXMLSource,'sourcefile')

        oFnUrl:cFileName   = cFileName(self.uSourceFile)
        oVal.text          = oFnUrl.urlstring
        oVal               = SubElement(oXMLSource,'targetpath')
        oVal.text          = self.uTargetPath
        # we do not write local by purpose

