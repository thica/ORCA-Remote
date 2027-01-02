# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING

from xml.etree.ElementTree          import Element
from kivy.uix.widget                import Widget
from kivy.metrics                   import dp
from ORCA.utils.typeconvert         import ToInt
from ORCA.utils.typeconvert         import ToFloat
from ORCA.utils.XML                 import GetXMLTextAttributeVar

from ORCA.widgets.base.Base         import cWidgetBase
from ORCA.widgets.core.Border       import cBorder
from ORCA.Globals import Globals

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage


__all__ = ['cWidgetBorder']

class cWidgetBorder(cWidgetBase):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-BORDER
    WikiDoc:TOCTitle:Border
    = BORDER =
    The border widget creates a colored border. You could specify the thickness of the border and the color
    There are only a few attributes for the border widget.

    The following attributes are additional attributes to common widget attributes
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "BORDER". Capital letters!
    |-
    |backgroundcolor
    |The background color of the border in hexadecimal RGBA format. It has to start with a pound sign (eg: #ff00ffff). Please use only low capital chars.
    |-
    |linewidth
    |The width of the line, should be a percentage with the same systax os for the width attribute
    |}</div>

    Below you see an example for a rectangle
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name="Border 1" type="BORDER" posx="%70" posy="%10" width="%8" height="of:width:self:*1.2"  backgroundcolor='#00FF0040'  />
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.uLineWidth: str    = ''
        self.iLineWidth: int = 1

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        """ Reads further Widget attributes from a xml node """

        bRet:bool=self.ParseXMLBaseNode(oXMLNode, oParentScreenPage, uAnchor)
        if bRet:
            self.uLineWidth  = GetXMLTextAttributeVar(oXMLNode=oXMLNode,uTag='linewidth', bMandatory=False, uDefault='1.0')
            if self.uBackGroundColor=='#00000000':
                self.aBackGroundColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color border')

            fPercentage:float=-1.0
            if not self.uLineWidth=='':
                if self.uLineWidth.startswith('of:'):
                    self.iLineWidth=self._ParseDimPosValue(self.uLineWidth)
                elif self.uLineWidth[0]=='%':
                    fPercentage=ToFloat(self.uLineWidth[1:])
                elif self.uLineWidth[0]=='d':
                   self.iLineWidth=dp(ToInt(self.uLineWidth[1:]))
                else:
                    self.iLineWidth=ToInt(self.uLineWidth)
            if not fPercentage == -1.0:
                # percentage of the width of the anchor in pixel
                self.iLineWidth = ToInt((fPercentage / 100) * self.iAnchorWidth / self.oDef.fRationX)
            self.iLineWidth = max(1,self.iLineWidth)

        return bRet

    def Create(self,oParent:Widget) -> bool:
        """ creates the Widget """
        self.AddArg('background_color',self.aBackGroundColor)
        self.AddArg('linewidth',str(self.iLineWidth))
        if self.CreateBase(Parent=oParent, Class=cBorder):
            self.oParent.add_widget(self.oObject)
            return True
        return False
