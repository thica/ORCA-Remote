# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Union
from typing import Callable

from kivy.uix.widget                    import Widget
from kivy.uix.boxlayout                 import BoxLayout
from kivy.uix.popup                     import Popup
from kivy.uix.textinput                 import TextInput
from kivy.logger                        import Logger
from kivy.clock                         import Clock

from ORCA.ui.BasePopup                  import cBasePopup,SettingSpacer
from ORCA.vars.Replace                  import ReplaceVars
from ORCA.vars.Access                   import SetVar
from ORCA.vars.Access                   import GetVar
from ORCA.widgets.core.MultiLineButton  import cMultiLineButton

from ORCA.Globals import Globals

__all__ = ['ShowKeyBoard','cInputKeyboard']

class cInputKeyboard(cBasePopup):
    """  Shows an Input keyboard """
    def __init__(self):
        super(cInputKeyboard, self).__init__()
        self.oTextInput:Union[TextInput,None]           = None
        self.oButtonCancel:Union[cMultiLineButton,None] = None
        self.uDestVar:str                               = ''
        self.oFktNotify:Union[Callable,None]             = None

    # noinspection PyUnusedLocal
    def ScheduledSetFocus(self, *largs) -> None:
        """ sets the focus to the input field, called by the clock, to avoid timing problems """
        self.oTextInput.focus=True

    def ShowKeyBoard(self,*,uDestVar:str,oFktNotify:Union[Callable,None], uTitle:str):
        """ create popup layout """
        uText:str
        oBtn: cMultiLineButton
        self.oFktNotify     = oFktNotify
        self.uDestVar       = uDestVar

        oContent:BoxLayout  = BoxLayout(orientation='vertical', spacing='5dp')
        self.oPopup         = Popup(title=uTitle,content=oContent, size_hint=(None, None), size=(Globals.iAppWidth*0.9,Globals.iAppHeight*0.35),auto_dismiss=False, pos_hint={'x': .05, 'top': 1})
        uText=GetVar(uVarName = self.uDestVar)
        if uText is None:
            uText=''
        Logger.debug('InputKeyboard: Preassigning Value [%s]' % uText)
        self.oTextInput = TextInput(text=uText,multiline=False, size_hint_y=None, height='30dp')
        self.oTextInput.bind(on_text_validate=self.On_Enter)

        # construct the content, widget are used as a spacer
        oContent.add_widget(Widget())
        oContent.add_widget(self.oTextInput)
        oContent.add_widget(Widget())
        oContent.add_widget(SettingSpacer())

        # 2 buttons are created for accept or cancel the current value
        oBtnlayout:BoxLayout      = BoxLayout(size_hint_y=None, height='50dp', spacing='5dp')
        oBtn                      = cMultiLineButton(text=ReplaceVars('$lvar(5008)'), halign='center', valign='middle')
        oBtn.bind (on_release=self.On_Enter)
        oBtnlayout.add_widget(oBtn)
        self.oButtonCancel        = cMultiLineButton(text=ReplaceVars('$lvar(5009)'), halign='center', valign='middle')
        self.oButtonCancel.bind(on_release=self.On_Cancel)
        oBtnlayout.add_widget(self.oButtonCancel)
        oContent.add_widget(oBtnlayout)

        #if we do setup the focus before the popup is shown, no vkeyboard is shown
        self.oPopup.bind(on_open=self.ScheduledSetFocus)
        self.oPopup.open()

    # noinspection PyUnusedLocal
    def On_Cancel(self,oMultiLineButton:cMultiLineButton) -> None:
        """ Reacts to pressing the cancel button """
        if self.oTextInput:
            self.oTextInput.focus = False
        cBasePopup.ClosePopup(self)

    def ClosePopup(self) -> None:
        """will be called by keyhandler, if esc has been pressed"""
        self.On_Cancel(self.oButtonCancel)

    # noinspection PyUnusedLocal
    def On_Enter(self,oMultiLineButton:cMultiLineButton) -> None:
        """
        Will be Called by Input Popup, if the users press Enter
        Closes the Popoup
        Hides Keyboard
        Passes Input string to destination variable
        Call Notifier Function
        """

        SetVar(uVarName = self.uDestVar, oVarValue = self.oTextInput.text)
        self.ClosePopup()
        # schedule action, after PopUp disappears
        if self.oFktNotify:
            Clock.schedule_once(self.fDoNotify, 0)
            #self.fDoNotify(self.oTextInput.text)

    # noinspection PyUnusedLocal
    def fDoNotify(self, *largs) -> None:
        """ helper """
        self.oFktNotify(self.oTextInput.text)


def ShowKeyBoard(*,uDestVar:str,oFktNotify:Union[Callable,None],  uTitle:str = '*') -> cInputKeyboard:
    """ convenience abstraction to show the keyboard class """
    if uTitle == '*':
        uTitle = ReplaceVars('$lvar(1072)')
    oInputKeyboard:cInputKeyboard  = cInputKeyboard()
    oInputKeyboard.ShowKeyBoard(uDestVar=uDestVar,oFktNotify=oFktNotify, uTitle=uTitle)
    return oInputKeyboard
