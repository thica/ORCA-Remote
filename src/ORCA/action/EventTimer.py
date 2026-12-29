# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                 import annotations
from typing                     import TYPE_CHECKING
from typing                     import Dict
from typing                     import List
from kivy.clock                 import Clock
from ORCA.utils.wait.IsWaiting  import IsWaiting
from ORCA.Globals               import Globals

if TYPE_CHECKING:
    from ORCA.action.Action import cAction

__all__ = ['cCustomTimer', 'cAllTimer']

# noinspection PyMethodMayBeStatic
class cAllTimer:
    """ Object for all event timer """
    aCustomTimer:Dict[str,cCustomTimer] = {}
    def HasTimer(self,*,uTimerName:str) -> bool:
        """ returns, if a timer exists"""
        return cAllTimer.aCustomTimer.get(uTimerName) is not None

    def AddTimer(self,*,uTimerName:str,oTimer:cCustomTimer) -> None:
        """ Adds a timer object """
        cAllTimer.aCustomTimer[uTimerName]=oTimer

    def DeleteTimer(self,*,uTimerName:str) -> None:
        """ Deletes a timer objects"""
        if self.HasTimer(uTimerName=uTimerName):
            cAllTimer.aCustomTimer[uTimerName].StopTimer()
            del cAllTimer.aCustomTimer[uTimerName]

    def DeleteAllTimer(self) -> None:
        """ Deletes all timer """
        if Clock is not None:
            for uTimerName in cAllTimer.aCustomTimer:
                cAllTimer.aCustomTimer[uTimerName].StopTimer()
        cAllTimer.aCustomTimer.clear()

class cCustomTimer:
    """ a single timer object """
    def __init__(self,*,uTimerName:str, uActionName:str, fTimerIntervall:float, bDoOnPause:bool):
        self.uTimerName:str         = uTimerName
        self.uActionName:str        = uActionName
        self.fTimerIntervall:float  = fTimerIntervall
        self.bStopped:bool          = False
        self.bDoOnPause:bool        = bDoOnPause

    def StartTimer(self) -> None:
        """ starts the timer """
        Clock.schedule_interval(self.DoTimer,self.fTimerIntervall)

    def StopTimer(self) -> None:
        """ stops the timer """
        Clock.unschedule(self.DoTimer)
        self.bStopped         = True

    # noinspection PyUnusedLocal
    def DoTimer(self,*largs) -> bool:
        """ executes the timer """
        if IsWaiting():
            if not self.bDoOnPause:
                return True

        aActions:List[cAction]=Globals.oActions.GetActionList(uActionName = self.uActionName, bNoCopy = False)
        if aActions is None:
            aActions = Globals.oEvents.CreateSimpleActionList(aActions=[{'string': self.uActionName, 'name': self.uActionName, 'force':True}])

        #Globals.oEvents.ExecuteActions(aActions=aActions, oParentWidget=None)
        Globals.oEvents.ExecuteActionsNewQueue(aActions=aActions, oParentWidget=None, bForce=self.bDoOnPause,uQueueName="DoTimer")
        return True
