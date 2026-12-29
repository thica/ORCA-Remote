# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                     import annotations
from typing                         import TYPE_CHECKING
from xml.etree.ElementTree          import Element
from kivy.uix.widget                import Widget
from ORCA.widgets.base.Base         import cWidgetBase
from ORCA.Globals                   import Globals

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetAnchor']

class cWidgetAnchor(cWidgetBase):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-ANCHOR
    WikiDoc:TOCTitle:Anchor
    = ANCHOR =
    The anchor widget has not a screen representation. It is used to create a virtual rectangle, where you can place widgets into. All widget coordinates are relative to the anchor position.

    There is only one additional attribute to common widget attributes

    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "ANCHOR". Capital letters!
    |}</div>

    Below you see an example for an anchor
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name='Anchor Left Buttons' type='ANCHOR' posx='%10' posy='of:totop:Anchor BottomGap' width='%19'  height='of:width:self:*2.8' >
        <xi:include href="$var(DEFINITIONPATH)/block_buttons_left.xml" parse="xml" />
    </element>
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        # For the Border
        self.AddArg('background_color', [1.0, 0.0, 1.0, 1.0])
        self.AddArg('linewidth', "1.0")

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        """ Reads from Xml """
        return self.ParseXMLBaseNode(oXMLNode,oParentScreenPage, uAnchor)

    def Create(self,oParent:Widget) -> bool:
        """ Creates the Widget """
        if Globals.bShowBorders:
            self.CreateBase(Parent=oParent,Class='')
            self.oObject = self.oParent
            self.FlipBorder()
            self.oObject = None
        return True

    def UpdateWidget(self):
        self.oObject = self.oParent
        self.FlipBorder()
        self.oObject = None
        return True
