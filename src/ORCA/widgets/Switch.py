# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                     import annotations
from typing                         import TYPE_CHECKING
from typing                         import Union
from typing                         import cast
from xml.etree.ElementTree          import Element
from kivy.uix.widget                import Widget
from ORCA.widgets.core.TouchButton  import cTouchButton

from ORCA.widgets.helper.WidgetType import eWidgetType
from ORCA.widgets.Button            import cWidgetButton
from ORCA.utils.XML                 import GetXMLTextAttribute
from ORCA.vars.Access               import SetVar
from ORCA.vars.Access               import GetVar
from ORCA.vars.Actions              import Var_Invert
from ORCA.utils.FileName            import cFileName
from ORCA.Globals import Globals

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetSwitch']

class cWidgetSwitch(cWidgetButton):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-SWITCH
    WikiDoc:TOCTitle:Switch
    = SWITCH =

    The switch widget action is based on the button widget, so refer the the button widget for further information. The switch widget can only be used for picture buttons, and it toggles the "normal" and the "pressed" pictures. The state of the button will passed to variable you have to provide, and toggles to '0" and '1"
    The following attributes are additional attributes to button widget attributes

    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "SWITCH". Capital letters!
    |-
    |destvar
    |The destination variable , which will be switched on state change. Will be set to "0" or "1"
    |-
    |group
    |You can group switches into a group, so that only one switch in a group will be active. Here can can provide a name to a switch, which belongs top a group. You can use the allbuttonsoff widget action to set all switches in a group to off
    |}</div>

    Below you see an example for a switch widget
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name="ButtonBiState" type="SWITCH"  posy="%40" height="of:width:self:*0.25" fontsize='%h50' caption='Switch Button' htextalign='center' vtextalign='middle' picturenormal="button wide*" destvar="STATUSBUTTONBISTATE" action="ToggleButtonBiState"/>
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.oFnButtonPictureNormalOrg:cFileName  = cFileName('')
        self.oFnButtonPicturePressedOrg:cFileName = cFileName('')
        self.uDestVar:str                         = ''
        self.uGroup:str                           = ''

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        """ Reads further Widget attributes from a xml node """
        bRet:bool = super().InitWidgetFromXml(oXMLNode=oXMLNode,oParentScreenPage=oParentScreenPage, uAnchor=uAnchor)
        self.uDestVar                         = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='destvar', bMandatory=False, vDefault=self.uName+'_switchstate')
        self.uGroup                           = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='group',   bMandatory=False, vDefault='')
        self.oFnButtonPictureNormalOrg        = cFileName(self.oFnButtonPictureNormal)
        self.oFnButtonPicturePressedOrg       = cFileName(self.oFnButtonPicturePressed)
        if GetVar(uVarName = self.uDestVar)=='1':
            self.oFnButtonPictureNormal,self.oFnButtonPicturePressed=self.oFnButtonPicturePressed,self.oFnButtonPictureNormal
        return bRet

    def Create(self,oParent:Widget) -> bool:
        """ creates the Widget """
        # the switch is changed on the release only, regardless how long it has been pressed
        self.AddArg('forceup', '1')
        return super().Create(oParent)

    def On_Button_Up(self,instance:cTouchButton) -> None:

        if instance.uTapType != 'up':
            return

        if Globals.oTheScreen.GuiIsBlocked():
            return

        self.Invert(instance)
        self.GroupSwitch()
        super(cWidgetSwitch, self).On_Button_Up(instance)

    def On_Button_Down(self,instance:cTouchButton) -> None:
        pass

    def Invert(self,instance:cTouchButton) -> None:
        """ Inverts the button state """
        if self.uGroup=='':
            self.InvertSwitch(instance)
            return
        if GetVar(uVarName = self.uDestVar)=='1':
            return
        self.InvertSwitch(instance)

    # noinspection PyUnusedLocal
    def InvertSwitch(self,instance:Union[cTouchButton,None]) -> None:
        """ Inverts and button and the var """
        if GetVar(uVarName = self.uDestVar)=='1':
            SetVar(uVarName = self.uDestVar, oVarValue = '0')
            self.SetPictureNormal( str(self.oFnButtonPictureNormalOrg),True)
            self.SetPicturePressed( str(self.oFnButtonPicturePressedOrg))
        else:
            SetVar(uVarName = self.uDestVar, oVarValue = '1')
            self.SetPictureNormal( str(self.oFnButtonPicturePressedOrg),True)
            self.SetPicturePressed( str(self.oFnButtonPictureNormalOrg))

    def GroupSwitch(self) -> None:
        """ Switches the button as part of a button group """
        if self.uGroup!='':
            if GetVar(uVarName = self.uDestVar)=='1':
                for oWidget in self.oParentScreenPage.dWidgetsID.values():
                    if oWidget.eWidgetType==eWidgetType.Switch:
                        oWidget=cast(cWidgetSwitch,oWidget)
                        # a switch with the same var is not a different switch (eg a recreated row of a scroll list)
                        if oWidget.uDestVar != self.uDestVar:
                            if oWidget.uGroup==self.uGroup:
                                SetVar(uVarName = oWidget.uDestVar, oVarValue = '1')
                                oWidget.InvertSwitch(None)

    def UpdateWidget(self):
        """ Updates the switch states based on the vars """
        if self.uGroup:
            if GetVar(uVarName = self.uDestVar)=='1':
                self.GroupSwitch()
                # return
        Var_Invert(self.uDestVar)
        self.InvertSwitch(None)
        super().UpdateWidget()
        return

    def AllButtonsOff(self):
        """ Sets all button / switches to off """
        if self.uGroup!='':
            for oWidget in self.oParentScreenPage.dWidgetsID.values():
                if oWidget.eWidgetType==eWidgetType.Switch:
                    # noinspection PyUnresolvedReferences
                    if oWidget.uGroup==self.uGroup:
                        oWidget=cast(cWidgetSwitch,oWidget)
                        SetVar(uVarName = oWidget.uDestVar, oVarValue = '1')
                        oWidget.InvertSwitch(None)

