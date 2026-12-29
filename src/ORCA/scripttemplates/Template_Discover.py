# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from typing import List
from typing import Optional

import threading

from kivy.uix.label         import Label
from kivy.uix.button        import Button
from kivy.uix.gridlayout    import GridLayout
from kivy.metrics           import dp
from kivy.clock             import ClockEvent
from kivy.clock             import Clock

from ORCA.utils.LogError    import LogError
from ORCA.scripts.BaseScript import cBaseScript
from ORCA.vars.Replace      import ReplaceVars
from ORCA.vars.QueryDict    import TypedQueryDict

from ORCA.Globals import Globals

class cDiscoverScriptTemplate(cBaseScript):
    """ template class for discover scripts """
    def __init__(self):
        cBaseScript.__init__(self)
        self.dDevices:Dict[str,TypedQueryDict]  = {}
        self.uType:str                          = 'DEVICE_DISCOVER'
        self.iLineHeight:int                    = dp(35)
        self.oGrid:Optional[GridLayout]         = None
        self.iDivide:int                        = 1
        self.bFirstLine:bool                    = True
        self.aThreads:List[threading.Thread]    = []
        self.ClockCheck:Optional[ClockEvent]    = None
        self.uScriptTitle:str                   = ''


    def RunScript(self, *args, **kwargs) -> Dict:
        """ main entry point to run the script """
        super().RunScript(*args, **kwargs)
        if 'createlist' in kwargs:
            self.oGrid = kwargs['oGrid']
            return self.CreateDiscoverList()
        else:
            return self.Discover(**kwargs)

    def AddHeaders(self) -> None:
        aHeaders:List[str] = self.GetHeaderLabels()
        self.iDivide = len(aHeaders) * 1

        self.oGrid.cols              = len(aHeaders)
        self.oGrid.row_default_height = self.iLineHeight
        self.oGrid.row_force_default = True
        self.oGrid.col_default_width = (Globals.iAppWidth * 0.9) / self.iDivide

        for uLabel in aHeaders:
            self.oGrid.add_widget(Label(text=ReplaceVars(uLabel)))

    def CreateDiscoverList(self) -> Dict:
        """ creates a list of discover results """
        try:
            self.bFirstLine = True
            self.dDevices.clear()
            self.ListDiscover()
        except Exception as e:
            LogError (uMsg='Template_Discover: Critical Error',oException=e)

        return self.dDevices

    def Discover(self,**kwargs) -> Dict:
        """ empty placeholder """
        return {}

    def GetHeaderLabels(self) -> List[str]:
        """ empty placeholder """
        return []

    def AddLine(self,aLine:List[str],dDevice:TypedQueryDict):
        """ adds a line to the discover results """
        aButtons:List[Button] = []

        for uText in aLine:
            oButton=Button(text=uText, text_size=(Globals.iAppWidth*0.9/(self.iDivide*1.2),self.iLineHeight*0.9), shorten=True)
            oButton.dDevice=dDevice
            aButtons.append(oButton)
            oButton.bind(on_release=self.CreateDiscoverList_ShowDetails)
            self.oGrid.add_widget(oButton)

        self.bFirstLine = False

    def ListDiscover(self) -> None:
        """ empty placeholder """
        pass

    def CreateDiscoverList_ShowDetails(self,instance) -> None:
        """ empty placeholder """
        pass

    def SendEndNotification(self):
        Globals.oNotifications.SendNotification(uNotification='DISCOVER_SCRIPTENDED', uDescription=f"from {self.uScriptTitle}", **{'script':self,'scriptname':self.uObjectName,'scriptstatus':'$lvar(6040)'})

    def SendStartNotification(self):
        Globals.oNotifications.SendNotification(uNotification='DISCOVER_SCRIPTSTARTED',uDescription=f"from {self.uScriptTitle}",**{'script':self,'scriptname':self.uObjectName,'scripttitle':self.uScriptTitle,'scriptstatus':'$lvar(6039)', 'grid':self.oGrid})

    # noinspection PyUnusedLocal
    def CheckFinished(self,*largs):
        # just for those discover scripts, who works with threads
        bNotFinished=False
        for oThread in self.aThreads:
            if oThread.is_alive():
                bNotFinished=True
        if not bNotFinished:
            self.ClockCheck.cancel()
            self.SendEndNotification()

    def StartFinishedCheck(self) -> None:
        """
        Starts the timer, which checks, if all discover threads have finished (see CheckFinished)
        A timer of a previous run (eg discover restarted, while the previous run is still running) is stopped before,
        otherwise it would never be stopped and would send end notifications forever
        """
        if self.ClockCheck is not None:
            self.ClockCheck.cancel()
        self.ClockCheck = Clock.schedule_interval(self.CheckFinished, 0.1)
