# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations
from typing import Dict
from typing import List
from typing import Any
from typing import Union

from xml.etree.ElementTree      import Element
from xml.etree.ElementTree      import SubElement
# from ORCA.utils.XML             import GetXMLTextValue


cLinkPar = Union[str,List[Dict]]
oLinkPar:cLinkPar = ''

dUserVars:Dict[str,Any]                     = {}
dUserVarLinks:Dict[str,List[cLinkPar]]      = {}
dDefVars:Dict[str,str]                      = {}
uRepContext:str                             = ''


def InitSystemVars() -> None:
    """
    Initializes the variable system. Should only be called once
    """
    dUserVars.clear()
    dUserVarLinks.clear()


def Vars_Persistence_WriteToXMLNode(*,oXMLNode:Element) -> None:
    """ writes object vars to a xml node """

    oXMLVars: Element
    oXMLVar:Element
    oXmlVarEntry: Element
    oXmlVarEntryName: Element
    oXmlVarEntryValue: Element

    oXMLVarLinks:Element
    uVarName:str

    oXMLVars: Element = SubElement(oXMLNode, 'vars')
    for uVarName in dUserVars.keys():
        if isinstance(dUserVars[uVarName],str) or isinstance(dUserVars[uVarName],bool)  or isinstance(dUserVars[uVarName],float):
            oXmlVarEntry = SubElement(oXMLVars, 'var')
            oXmlVarEntryName= SubElement(oXmlVarEntry, 'name')
            oXmlVarEntryName.text=uVarName
            oXmlVarEntryValue= SubElement(oXmlVarEntry, 'value')
            oXmlVarEntryValue.text=dUserVars[uVarName]
        else:
            print (f"Not Saved variable: {uVarName} {type(dUserVars[uVarName])}")
            pass


def Vars_Persistence_ReadFromXMLNode(*,oXMLNode:Element) -> None:

    oXMLVars: Element
    oXMLVar:Element
    uVarName:str

    oXMLVars: Element = oXMLNode.find('vars')
    if oXMLVars is not None:
        for oXMLVar in oXMLVars.findall('var'):
            uVarName = oXMLVar.find('name').text
            dUserVars[uVarName]=oXMLVar.find('value').text

