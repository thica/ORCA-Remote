# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.gesture           import Gesture
from xml.etree.ElementTree  import Element
from ORCA.utils.XML         import GetXMLTextAttribute

__all__ = ['cGesture']

class cGesture:
    """ Gesture Abstraction Object """
    def __init__(self):
        self.uGestureName:str           =  ''
        self.oGesture:Gesture           =  Gesture()
        self.uGestureString:str         =  ''
    def ParseGestureFromXMLNode(self,*,oXMLNode:Element) -> None:
        """ Parses a gesture from an xml object """
        self.uGestureName               =  GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='name',bMandatory=True,vDefault='')
        self.uGestureString             =  GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='data',bMandatory=True,vDefault='')
