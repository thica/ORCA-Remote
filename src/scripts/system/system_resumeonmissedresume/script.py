# -*- coding: utf-8 -*-
#

"""
    ORCA Open Remote Control Application
    Copyright (C) 2013-2027  Carsten Thielepape
    Please contact me by : https://www.orca-remote.org

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""
from typing                                 import Union
from typing                                 import Dict

from datetime                               import datetime
from datetime                               import timedelta
from kivy.clock                             import Clock
from kivy.logger import Logger

from ORCA.scripttemplates.Template_System   import cSystemTemplate
from ORCA.Globals                           import Globals

'''
<root>
  <repositorymanager>
    <entry>
      <name>Resume Checker</name>
      <description language='English'>Script to handle missing resume event</description>
      <description language='German'>Script um fehlendes resume zu managen</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/system/system_resumeonmissedresume</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/system_resumeonmissedresume.zip</sourcefile>
          <targetpath>scripts/system</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''



class cScript(cSystemTemplate):
    """
    WikiDoc:Doc
    WikiDoc:Context:Scripts
    WikiDoc:Page:Scripts-system_timer
    WikiDoc:TOCTitle:Script System Timer
    = System Timer Evenets=

    This is a helper script to schedule timer events
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |cmd_type
    |The requested helper function: Only "Register" od "UnRegister"
    |}</div>

    WikiDoc:End
    """

    def __init__(self):
        super().__init__()
        self.uSubType           = 'EVENTS'
        self.uSortOrder         = 'auto'
        self.uIniFileLocation   = 'none'
        self.iWaitImeOutMS      = 5000
        self.oClock             = None

    def Register(self,*args,**kwargs) -> None:
        # disabled
        # Globals.oNotifications.RegisterNotification(uNotification='on_pause',fNotifyFunction=self.HandlePause,uDescription='Script ResumeOnMissewdResume')
        # Globals.oNotifications.RegisterNotification(uNotification='on_resume', fNotifyFunction=self.HandleResume, uDescription='Script ResumeOnMissewdResume')
        Globals.oWaitStartTime = datetime.now()
        # after 5 seconds we fire the on_resume, if the system misses it
        Globals.oWaitEndTime   = Globals.oWaitStartTime+timedelta(milliseconds=self.iWaitImeOutMS)
        # we check every 0.1 seconds if the system has fire a resume event
        # disabled
        # self.oClock=Clock.schedule_interval(self.CheckAppWaitWaitPasses, 0.5)
        Logger.info(f"ResumeTimer: Register: start: {Globals.oWaitStartTime.strftime('%H %M %S')}  End: {Globals.oWaitEndTime.strftime('%H %M %S')}")


    def HandlePause(self,*args,**kwargs) -> Union[Dict,None]:
        # On some Android Systems, it's not reliable to get a on_resume event, so we wait max 5 seconds and fire it
        Globals.oWaitStartTime = datetime.now()
        # after 5 seconds we fire the on_resume, if the system misses it
        Globals.oWaitEndTime = Globals.oWaitStartTime + timedelta(milliseconds=self.iWaitImeOutMS)
        Logger.info(f"ResumeTimer: HandlePause: start: {Globals.oWaitStartTime.strftime('%H %M %S')}  End: {Globals.oWaitEndTime.strftime('%H %M %S')}")
        return None

    def HandleResume(self,*args,**kwargs) -> Union[Dict,None]:
        Globals.oWaitStartTime = datetime.now()
        Globals.oWaitEndTime = Globals.oWaitStartTime + timedelta(milliseconds=self.iWaitImeOutMS)
        return None

    def CheckAppWaitWaitPasses(self, *largs) ->bool:

        #Endless loop to check, if we resumed after sleep

        Logger.info(f"ResumeTimer: CheckAppWaitWaitPasses 1: Sleep {Globals.bOnSleep} start: {Globals.oWaitStartTime.strftime('%H %M %S')}  End: {Globals.oWaitEndTime.strftime('%H %M %S')}")

        if not Globals.bOnSleep:
            Logger.info(f"ResumeTimer: CheckAppWaitWaitPasses 2: Sleep {Globals.bOnSleep} start: {Globals.oWaitStartTime.strftime('%H %M %S')}  End: {Globals.oWaitEndTime.strftime('%H %M %S')}")
            Globals.oWaitEndTime = Globals.oWaitStartTime + timedelta(milliseconds=self.iWaitImeOutMS)
        else:
            Logger.info(f"ResumeTimer: CheckAppWaitWaitPasses 3: Sleep {Globals.bOnSleep} start: {Globals.oWaitStartTime.strftime('%H %M %S')}  End: {Globals.oWaitEndTime.strftime('%H %M %S')}")
            if Globals.oWaitEndTime<datetime.now():
                Logger.info(f"ResumeTimer: CheckAppWaitWaitPasses 4 (Waking up): Sleep {Globals.bOnSleep} start: {Globals.oWaitStartTime.strftime('%H %M %S')}  End: {Globals.oWaitEndTime.strftime('%H %M %S')}")
                Globals.oApp.on_resume()
        return True

    def DeInit(self, **kwargs) -> None:
        super().DeInit()
        if self.oClock is not None:
            Clock.unschedule(self.oClock)





