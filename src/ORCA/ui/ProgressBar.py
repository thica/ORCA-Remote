# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                         import Union
from kivy.uix.widget                import Widget
from kivy.uix.label                 import Label
from kivy.uix.progressbar           import ProgressBar
from kivy.uix.boxlayout             import BoxLayout
from kivy.uix.popup                 import Popup
from kivy.uix.button                import Button

from ORCA.ui.BasePopup              import cBasePopup
from ORCA.ui.BasePopup              import SettingSpacer
from ORCA.vars.Replace              import ReplaceVars

from ORCA.Globals import Globals

__all__ = ['cProgressBar']

class cProgressBar(cBasePopup):
    """ Progressbar popup class """

    def __init__(self):
        super(cProgressBar, self).__init__()
        self.oLabel:Union[Label,None]               = None
        self.oProgressText:Union[Label,None]        = None
        self.oProgressBar:Union[ProgressBar,None]   = None
        self.iMax:int                               = 100
        self.iPosition:int                          = 0
        self.bCancel:bool                           = False
        self.uMessage:str                           = ''
        self.uTitle:str                             = ''

        self.uSaveMessage:str                       = ''
        self.uSaveTitle:str                         = ''
        self.iSaveMax:int                           = 0
        self.iSavePosition:int                      = 0
        self.bFlagSave:bool                         = False

    def Show(self,*,uTitle:str,uMessage:str,iMax:int, bNoCancelButton:False) -> Popup:
        """ Shows the Popup """
        self.iMax           = iMax
        self.bCancel        = False
        oContent:BoxLayout  = BoxLayout(orientation='vertical', spacing='5dp')
        iHeight:int         = int(Globals.iAppHeight*0.5)
        if Globals.uDeviceOrientation=='landscape':
            iHeight=int(Globals.iAppHeight*0.9)
        self.oPopup         = Popup(title=ReplaceVars(uTitle),content=oContent, size=(Globals.iAppWidth*0.9,iHeight),size_hint=(None, None),auto_dismiss=False)
        self.oLabel         = Label(text=ReplaceVars(uMessage), text_size=(Globals.iAppWidth*0.86, None), shorten=True, valign='top',halign='left')
        self.oProgressText  = Label(valign='top',halign='center',text_size=(Globals.iAppWidth*0.86, None), shorten=True)
        oContent.add_widget(Widget())
        oContent.add_widget(self.oLabel)
        oContent.add_widget(Widget())
        self.oProgressText.text=''

        self.oProgressBar = ProgressBar(size_hint_y=None, height='50dp', max=iMax)
        oContent.add_widget(self.oProgressBar)
        oContent.add_widget(self.oProgressText)
        oContent.add_widget(SettingSpacer())
        oBtn:Button = Button(size_hint_y=None, height='50dp',text=ReplaceVars('$lvar(5009)'))
        oBtn.bind(on_release=self.OnCancel)
        if not bNoCancelButton:
            oContent.add_widget(oBtn)
        self.oPopup.open()
        self.uTitle = uTitle
        self.uMessage = uMessage
        return self.oPopup

    def Update(self,iCurrent:int,uTxt:str=None) -> None:
        """ Updates the progressbar """
        if iCurrent>=0 and self.iMax:
            self.oProgressBar.value = iCurrent
            self.iValue = iCurrent
            self.oProgressText.text = r"[%3.2f%%]" % (iCurrent * 100. / self.iMax)
        if uTxt:
            self.oLabel.text = uTxt
            self.uMessage = uTxt

    def SetTitle(self,uTitle:str):
        self.oPopup.title = uTitle
        self.uTitle = uTitle


    def ReInit(self,uTitle:str,uMessage:str,iMax:int) -> None:
        """ Re-Starts the progressbar """
        self.oPopup.title       = ReplaceVars(uTitle)
        self.oLabel.text        = ReplaceVars(uMessage)
        self.oProgressBar.value = 0
        self.bCancel            = False
        self.iPosition          = 0
        self.SetMax(iMax)
        self.uTitle = uTitle
        self.uMessage = uMessage

    def SetMax(self,iMax:int) -> None:
        """ Sets the maximal Progressbar Value """
        self.oProgressBar.max   = iMax
        self.iMax               = iMax

    # noinspection PyUnusedLocal
    def OnCancel(self, *largs) -> None:
        """ Cancel event handler """
        self.bCancel=True

    def ClosePopup(self) -> None:
        """ will be called by keyhandler, if esc has been pressed """
        self.OnCancel(self)
        cBasePopup.ClosePopup(self)
    def GetTitle(self) -> str:
        """ Returns the title of the Popup """
        return self.uTitle
    def GetMessage(self) -> str:
        """ Returns the message of the Popup """
        return self.uMessage
    def GetPosition(self) -> int:
        """ Returns the index/position of the ProgressBAr """
        return self.iPosition
    def GetMax(self) -> int:
        """ Returns the max value of the ProgressBAr """
        return self.iMax
    def SaveValues(self) -> None:
        self.uSaveMessage=self.uMessage
        self.uSaveTitle=self.uTitle
        self.iSaveMax=self.iMax
        self.iSavePosition=self.iPosition
        self.bFlagSave=True
    def RestoreValues(self) -> None:
        if self.bFlagSave:
            self.uMessage = self.uSaveMessage
            self.uTitle = self.uSaveTitle
            self.iMax = self.iSaveMax
            self.iPosition = self.iSavePosition
            self.oProgressBar.max = self.iMax
            self.oProgressBar.value = self.iPosition
            self.oProgressText.text = self.uSaveMessage
            self.oPopup.title=self.uSaveTitle

