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

from datetime                               import datetime
from kivy.clock                             import Clock
from ORCA.scripttemplates.Template_System   import cSystemTemplate
from ORCA.Globals                           import Globals

'''
<root>
  <repositorymanager>
    <entry>
      <name>System Time</name>
      <description language='English'>Script to schedule timer messages</description>
      <description language='German'>Script um Zeit Nachrichten zu senden</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/system/system_timer</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/system_timer.zip</sourcefile>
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
        self.uSubType           = 'TIMER'
        self.uSortOrder         = 'last'
        self.uIniFileLocation   = 'none'
        self.oLastSchedule      = datetime.now()

    def Register(self,*args,**kwargs) -> None:
        Clock.schedule_interval(self.fTimerSecond, 1)
        return None
    def UnRegister(self, *args, **kwargs) -> None:
        Clock.unschedule(self.fTimerSecond)
        return None
    def fTimerSecond(self,*largs):
        oNow= datetime.now()
        Globals.oNotifications.SendNotification(uNotification='on_second')
        if oNow.minute != self.oLastSchedule.minute:
            Globals.oNotifications.SendNotification(uNotification='on_minute')
        if oNow.hour != self.oLastSchedule.hour:
            Globals.oNotifications.SendNotification(uNotification='on_hour')
        if oNow.day != self.oLastSchedule.day:
            Globals.oNotifications.SendNotification(uNotification='on_day')
        self.oLastSchedule = oNow





