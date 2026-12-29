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

import logging
import time

import kivy
from kivy.logger  import Logger
from ORCA.scripttemplates.Template_System import cSystemTemplate
from ORCA.utils.FileName import cFileName
from ORCA.Globals import Globals
from ORCA.vars.Access import AddArrayVar

'''
<root>
  <repositorymanager>
    <entry>
      <name>System Debug Logger</name>
      <description language='English'>Script to add timestamps to the logfile</description>
      <description language='German'>Script um einen Zeitstempel zum Logfile hinzuzufügen</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/system/system_debuglogger</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/system_debuglogger.zip</sourcefile>
          <targetpath>scripts/system</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

class LoggerPatch:
    """ Patches the logger to add timestamp """

    def __init__(self):

        oHandler = None

        self.emit_org = None
        self.oFormatter = logging.Formatter(None)

        if Logger.hasHandlers():
            if len(Logger.handlers):
                oHandler = Logger.handlers[0]
            else:
                if len(Logger.parent.handlers):
                    oHandler = Logger.parent.handlers[0]

            if oHandler is not None:
                # Wurde der Handler bereits gepatcht? Dann die echte Original-emit verwenden,
                # statt eine weitere Schicht darüber zu legen
                oOldPatch = getattr(oHandler, '_orca_logger_patch', None)
                if oOldPatch is not None:
                    self.emit_org = oOldPatch.emit_org
                else:
                    self.emit_org = oHandler.emit

                oHandler.emit = self.emit
                oHandler._orca_logger_patch = self
                self.oHandler = oHandler

    def emit(self,record) -> None:
        """ we do not use the formatter by purpose as it runs on failure
        if the message string contains format characters   """

        iMaxLen:int = 800

        try:
            oCurrentTime = self.oFormatter.converter(record.created)
            uF:str       = time.strftime('%Y-%m-%d %H.%M.%S', oCurrentTime)
            uS:str       = u'%s.%03d: ' % (uF, record.msecs)
            uMsg:str     = record.msg
            if len(uMsg)>iMaxLen:
                if not 'Traceback (most recent call last)' in uMsg:
                    sTimeStampFile:str= f"{time.strftime('%H_%M_%S', oCurrentTime)}_{record.msecs}"
                    uFileName: str = f'{Globals.oFnLog.basename_without_extension}_{sTimeStampFile}.txt'
                    oFileName:cFileName=cFileName(Globals.oParameter.oPathLog)+uFileName
                    oFile=open(oFileName.string,'w')
                    oFile.write(record.msg)
                    oFile.close()
                    record.msg=f'{uMsg[:max(iMaxLen-300,100)]} ... Details in {uFileName}'
                    if len(Globals.aFnLogDetails)==0:
                        Globals.aFnLogDetails.append(Globals.oFnLog)
                        AddArrayVar(uVarName="LOGFILE_FULL",oVarValue=Globals.oFnLog.string)
                        AddArrayVar(uVarName="LOGFILE_BASE", oVarValue=Globals.oFnLog.basename)
                    Globals.aFnLogDetails.append(oFileName)
                    AddArrayVar(uVarName="LOGFILE_FULL", oVarValue=oFileName.string)
                    AddArrayVar(uVarName="LOGFILE_BASE", oVarValue=oFileName.basename)
            # record.msg = s+str(record.msg.encode('ascii', 'ignore'))
            record.msg = uS + record.msg
            self.emit_org(record)
        except Exception as e:
            self.emit_org(record)
            print (e)
            pass


class cScript(cSystemTemplate):
    """
    WikiDoc:Doc
    WikiDoc:Context:Scripts
    WikiDoc:Page:Scripts-system_debuglogger
    WikiDoc:TOCTitle:Script System Debuglogger
    = System Debugging extension for Logfiles=

    This is a helper script to add debug information to the ORCA logfiles. Normally not available in the final release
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
        self.uSubType           = 'DEBUG'
        self.uSortOrder         = 'last'
        self.oLoggerPatch       = None
        self.uIniFileLocation   = 'none'

    def Register(self,*args,**kwargs) -> None:
        if Logger.level == logging.DEBUG:
            self.oLoggerPatch = LoggerPatch()

