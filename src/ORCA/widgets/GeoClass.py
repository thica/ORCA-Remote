# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                     import annotations
from typing                         import TYPE_CHECKING
from xml.etree.ElementTree          import Element
from kivy.uix.widget                import Widget
from ORCA.widgets.base.Base         import cWidgetBase
from ORCA.widgets.base.BaseBase     import cWidgetBaseBase
from ORCA.widgets.base.BaseAction   import cWidgetBaseAction
from ORCA.vars.Replace              import ReplaceVars

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetGeoClass']

class cWidgetGeoClass(cWidgetBase,cWidgetBaseAction,cWidgetBaseBase):
    """ base class for circles and rectangles """
    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.oGeoClass=None

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        """ Reads further Widget attributes from a xml node """
        return self.ParseXMLBaseNode(oXMLNode,oParentScreenPage , uAnchor)

    def Create(self,oParent:Widget) -> bool:
        """ creates the Widget """
        self.AddArg('background_color',self.aBackGroundColor)
        if self.CreateBase(Parent=oParent, Class=self.oGeoClass):
            if self.uActionName !='' or self.uActionNameDoubleTap !='' :
                self.oObject.bind(on_q_release  = self.On_Button_Up)
                self.oObject.bind(on_q_press    = self.On_Button_Down)
            self.oObject.bind(on_gesture=self.On_Gesture)
            self.oParent.add_widget(self.oObject)
            return True
        return False

    def SetWidgetColor(self,uBackgroundColor) -> bool:
        super().SetWidgetColor(uBackgroundColor)
        if self.oObject:
            self.oObject.SetColor(self.aBackGroundColor)
        return True

    def UpdateWidget(self):
        self.SetWidgetColor(ReplaceVars(self.uBackGroundColor))
