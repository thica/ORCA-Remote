# -*- coding: utf-8 -*-
# WEBSOCKET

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

from __future__                                 import annotations
from typing                                     import TYPE_CHECKING
from typing                                     import Dict
from typing                                     import Optional
from typing                                     import List
from datetime                                   import datetime
from datetime                                   import timedelta

from threading                                  import Lock
from ws4py.client.threadedclient                import WebSocketClient
from ORCA.interfaces.BaseInterface              import cBaseInterFace
from ORCA.interfaces.BaseInterfaceSettings      import cBaseInterFaceSettings
from ORCA.vars.Replace                          import ReplaceVars
from ORCA.vars.Access                           import SetVar
from ORCA.utils.typeconvert                     import ToUnicode, ToList, ToFloat
from ORCA.utils.wait.StartWait                  import StartWait
from ORCA.utils.Sleep                           import fSleep
from ORCA.action.Action                         import cAction
from ORCA.utils.FileName                        import cFileName
from ORCA.actions.ReturnCode                    import eReturnCode
from ORCA.utils.platform                        import OS_Ping

if TYPE_CHECKING:
    from ORCA.interfaces.BaseTrigger import cBaseTrigger

oLock                       = Lock()

'''
<root>
  <repositorymanager>
    <entry>
      <name>Websocket</name>
      <description language='English'>Sends commands via the Websocket protocol</description>
      <description language='German'>Sendet Befehle via dem Websocket protokoll</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/interfaces/websocket</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/interfaces/websocket.zip</sourcefile>
          <targetpath>interfaces</targetpath>
        </source>
      </sources>
      <dependencies>
        <dependency>
          <type>scripts</type>
          <name>UPNP Discover</name>
        </dependency>
      </dependencies>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

class cInterface(cBaseInterFace):

    class cInterFaceSettings(cBaseInterFaceSettings):

        class cWebSocketClient(WebSocketClient):
            cInterFaceSettings: cInterface.cInterFaceSettings
            def __init__(self,url, protocols=None, extensions=None, heartbeat_freq=None, ssl_options=None, headers=None, exclude_headers=None):
                super().__init__(url, protocols, extensions, heartbeat_freq, ssl_options, headers, exclude_headers)
                self.oSetting: Optional[cInterface.cInterFaceSettings]=None
            def SetSettingObject(self, oSetting:cInterface.cInterFaceSettings) -> None:
                self.oSetting = oSetting
            def opened(self) -> None:
                self.oSetting.ShowDebug(uMsg='Websocket opened')
            def closed(self, code, reason=None) -> None:
                self.oSetting.ShowDebug(uMsg=f'Websocket closed! Code: {code}  Reason: {reason}')
                # self.oSetting.bIsConnected = False
            def received_message(self, m) -> None:
                self.oSetting.Receive(m.data)
            @property
            def handshake_headers(self):
                aRemoveHeaders:List[str] = ToList(self.oSetting.aIniSettings.uRemoveHeader)
                headers = super(WebSocketClient, self).handshake_headers
                aRet:List[tuple] = []
                for k, v in headers:
                    if k.lower() not in aRemoveHeaders:
                        aRet.append((k,v))
                return aRet



        def __init__(self,oInterFace:cInterface):
            super().__init__(oInterFace)
            self.oWebSocket:Optional[WebSocketClient]     = None
            self.uRetVar                                  = ''

            # default config fits for KODI
            self.aIniSettings.uHost                       = 'discover'
            self.aIniSettings.uPort                       = '9090'
            self.aIniSettings.uService                    = 'ws://$cvar(HOST):$cvar(PORT)/jsonrpc'
            self.aIniSettings.uRemoveHeader               = 'origin'
            self.aIniSettings.uFNCodeset                  = 'CODESET_websocket_KODI-Leia.xml'
            self.aIniSettings.uParseResultOption          = 'json'
            self.aIniSettings.uDiscoverScriptName         = 'discover_upnp'
            self.aIniSettings.fDISCOVER_UPNP_timeout      = 5.0
            self.aIniSettings.uDISCOVER_UPNP_models       = '["Kodi"]'
            self.aIniSettings.uDISCOVER_UPNP_servicetypes = 'upnp:rootdevice'
            self.aIniSettings.uDISCOVER_UPNP_manufacturer = 'XBMC Foundation'
            self.aIniSettings.uDISCOVER_UPNP_prettyname   = ''
            self.aIniSettings.bDISCOVER_UPNP_returnport   = False
            self.aIniSettings.bNeedsPause                 = True
            self.aIniSettings.bNeedsResume                = True
            self.bWaitFlag                                = False # Flag if we are waiting for a response

        def Connect(self) -> bool:

            iTryCount:int = 0

            if not super().Connect():
                return False

            self.ShowDebug(uMsg='Interface trying to connect...')

            if not OS_Ping(self.aIniSettings.uHost,100):
                self.ShowDebug(uMsg='Ping not successful...')
                self.bIsConnected = False
                return False


            for iTryCount in range(2):
                try:
                    if self.oWebSocket is None or self.oWebSocket.sock is None or iTryCount!=0:
                        uURL = ReplaceVars(self.aIniSettings.uService)
                        uURL = ReplaceVars(uURL,self.oInterFace.uObjectName+'/'+self.uConfigName+'CONFIG_')
                        self.oWebSocket=self.cWebSocketClient(uURL, heartbeat_freq=2.0)
                        self.oWebSocket.SetSettingObject(self)
                    self.oWebSocket.connect()
                    self.bInConnect   = True
                    self.bIsConnected = True
                    self.ExecuteStandardAction('logon')
                    self.bInConnect = False
                    self.bIsConnected =True
                    break
                except Exception as e:
                    if iTryCount!=0:
                        self.ShowError(uMsg='Interface Websocket not connected: Cannot open socket #2:'+self.aIniSettings.uHost+':'+self.aIniSettings.uPort,oException=e)
                        self.bOnError=True
                        return False
            if self.bIsConnected:
                self.ShowDebug(uMsg='Interface Websocket connected!')
            else:
                self.ShowError(uMsg='Unable to connect Interface Websocket')
            return True

        def Disconnect(self) -> bool:

            if not super().Disconnect():
                self.ShowDebug(uMsg='Interface Websocket Disconnect #1: Connection is already closed, no further actions')
                return False
            self.ShowDebug(uMsg='Interface Websocket Disconnect #2:Closing Connection')

            try:
                self.ExecuteStandardAction('logoff')
                self.oWebSocket.close()
            except Exception:
                pass
            self.bOnError = False
            return True

        def Receive(self, uResponse:str):

            oLock.acquire()

            aActionTrigger:Optional[List[cBaseTrigger]]
            uResponse = ToUnicode(uResponse)
            self.ShowDebug (uMsg=f" Response (Receive): {uResponse}")
            if self.oAction is not None:
                uCmd,uRetVal=self.oInterFace.ParseResult(self.oAction,uResponse,self)
                self.ShowDebug(uMsg=f' Parsed Responses: {uRetVal}')
                if not self.uRetVar=='' and not uRetVal=='':
                    SetVar(uVarName = self.uRetVar, oVarValue = uRetVal)
                # We do not need to wait for a response anymore
                StartWait(0)
                self.oAction=None
            else:
                oAction:Optional[cAction] = self.dStandardActions['defaultresponse']
                if oAction:
                    self.ShowDebug(uMsg=' Found / Executing "defaultresponse"')
                    uCommand = self.oInterFace.ParseResult(oAction, uResponse, self)
                    uFunction:str = oAction.dActionPars.get('function','')
                    if uFunction:
                        uActionStringSave = oAction.dActionPars.get('commandname','')
                        oAction.dActionPars['commandname'] = uFunction
                        self.ShowDebug(uMsg=f' Executing function of defaultresponse: {uFunction}')
                        self.oInterFace.DoAction(oAction=oAction)
                        oAction.dActionPars['commandname'] = uActionStringSave

                    if not isinstance(uCommand, str):
                        if len(uCommand)>0:
                            uCommand = uCommand[0]

                    # we have a notification issued by the device, so let's have a look, if we have a trigger assigned to it
                    aActionTrigger=self.GetTrigger(uCommand)
                    if aActionTrigger is None:
                        aActionTrigger = self.GetTrigger('defaulttriggerfunction')
                    if aActionTrigger is not None:
                        for oActionTrigger in aActionTrigger:
                            self.CallTrigger(oActionTrigger,uResponse)
                    else:
                        self.ShowDebug(uMsg=f'Receive: Discard message (No Trigger found):{uCommand}:{uResponse}')
            self.bWaitFlag = False
            oLock.release()

    def __init__(self):
        super().__init__()
        self.dSettings:Dict      = {}
        self.oSetting       = None
        self.uResponse      = ''
        self.iWaitMs        = 100

    def Init(self, uObjectName: str, oFnObject: Optional[cFileName] = None) -> None:
        super().Init(uObjectName=uObjectName, oFnObject=oFnObject)
        self.oObjectConfig.dDefaultSettings['Host']['active']                        = 'enabled'
        self.oObjectConfig.dDefaultSettings['Port']['active']                        = 'enabled'
        self.oObjectConfig.dDefaultSettings['User']['active']                        = 'enabled'
        self.oObjectConfig.dDefaultSettings['Password']['active']                    = 'enabled'
        self.oObjectConfig.dDefaultSettings['FNCodeset']['active']                   = 'enabled'
        self.oObjectConfig.dDefaultSettings['TimeOut']['active']                     = 'disabled' # replaced by timeoutreceive
        self.oObjectConfig.dDefaultSettings['TimeOutReceive']['active']              = 'enabled'
        self.oObjectConfig.dDefaultSettings['TimeToClose']['active']                 = 'enabled'
        self.oObjectConfig.dDefaultSettings['DisableInterFaceOnError']['active']     = 'enabled'
        self.oObjectConfig.dDefaultSettings['DiscoverSettingButton']['active']       = 'enabled'
        self.oObjectConfig.dDefaultSettings['RetryCount']['active']                  = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsPause']['active']                  = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsRestore']['active']                = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsResume']['active']                 = 'enabled'


    def GetConfigJSON(self) -> Dict:
        return {
                'Service':      {'active': 'enabled', 'order': 3, 'type': 'string',  'title': '$lvar(IFACE_WEBSOCKET_1)', 'desc': '$lvar(IFACE_WEBSOCKET_2)', 'section': '$var(ObjectConfigSection)','key': 'Service',       'default':'ws://$cvar(HOST):$cvar(PORT)/jsonrpc'},
                'RemoveHeader': {'active': 'enabled', 'order': 4, 'type': 'string',  'title': '$lvar(IFACE_WEBSOCKET_3)', 'desc': '$lvar(IFACE_WEBSOCKET_4)', 'section': '$var(ObjectConfigSection)','key': 'RemoveHeader',  'default':''}
                }

    def DeInit(self, **kwargs) -> None:
        super().DeInit(**kwargs)
        for uSettingName in self.dSettings:
            self.dSettings[uSettingName].DeInit()

    def SendCommand(self,oAction:cAction,oSetting:cInterFaceSettings,uRetVar:str,bNoLogOut:bool=False) -> eReturnCode:
        super().SendCommand(oAction=oAction,oSetting=oSetting,uRetVar=uRetVar,bNoLogOut=bNoLogOut)

        if uRetVar!='':
            oAction.uGlobalDestVar=uRetVar
        # fTimeOut:float = oSetting.aIniSettings.fTimeOut
        # fTimeOut = ToFloat(oAction.dActionPars.get('timeout',fTimeOut))
        fTimeOutReceive:float = oSetting.aIniSettings.fTimeOut
        fTimeOutReceive = ToFloat(oAction.dActionPars.get('timeoutreceive',fTimeOutReceive))
        iTryCount        = 0
        eRet:eReturnCode = eReturnCode.Error

        # just to please LG WEBOS as for some functions they need two sockets
        oSecondWebSocket:Optional[WebSocketClient] = None
        uSecondWebSocketAddress = oSetting.GetContextVarComplete(uVarName=oAction.dActionPars.get('socket', ''))
        if uSecondWebSocketAddress:
            oSecondWebSocket=oSetting.cWebSocketClient(uSecondWebSocketAddress, heartbeat_freq=2.0)
            oSecondWebSocket.SetSettingObject(oSetting)
            oSecondWebSocket.connect()

        #Logger.info ('Interface '+self.sInterFaceName+': Sending Command: '+sCommand + ' to '+oSetting.sHost+':'+oSetting.sPort)
        while iTryCount<oSetting.aIniSettings.iRetryCount:
            iTryCount+=1
            if iTryCount>1:
                oSetting.Disconnect()

            oSetting.Connect()

            if oSetting.bIsConnected:
                uMsg=oAction.uCmd
                try:

                    uMsg            =oSetting.GetContextVarComplete(uVarName=uMsg)
                    oAction.uGetVar =oSetting.GetContextVarComplete(uVarName=oAction.uGetVar)

                    oSetting.uMsg=uMsg
                    oSetting.uRetVar=uRetVar
                    oSetting.uRetVar=uRetVar

                    oSetting.oAction = oAction
                    uLogMsg = uMsg.encode('ascii', 'replace').decode('ascii')
                    self.ShowInfo (uMsg='Sending Command: '+uLogMsg + ' to '+oSetting.aIniSettings.uHost+':'+oSetting.aIniSettings.uPort,uParConfigName=oSetting.uConfigName)
                    #All response comes to receiver thread, so we should hold the queue until vars are set

                    if oSecondWebSocket is None:
                        oSetting.oWebSocket.send(uMsg)
                    else:
                        oSecondWebSocket.send(uMsg)

                    if oAction.bWaitForResponse:
                        oWaitStartTime = datetime.now()
                        oWaitEndTime = oWaitStartTime + timedelta(milliseconds=fTimeOutReceive*1000)

                        oSetting.bWaitFlag = True
                        while datetime.now()<oWaitEndTime:
                            if not oSetting.bWaitFlag:
                                break
                            fSleep(fSeconds=0.01)
                        if oSetting.bWaitFlag:
                            raise Exception("TimeOutReceive")

                    eRet = eReturnCode.Success
                    if oSecondWebSocket is not None:
                        oSecondWebSocket.close()
                    break
                except Exception as e:
                    self.ShowError(uMsg='Can\'t send message',uParConfigName=oSetting.uConfigName,oException=e)
                    eRet = eReturnCode.Error
                    oSetting.Disconnect()
                    oSetting.bOnError=True
                    if not uRetVar=='':
                        SetVar(uVarName = uRetVar, oVarValue = 'Error')
            else:
                if not uRetVar=='':
                    SetVar(uVarName = uRetVar, oVarValue = 'Error')

        # self.CloseSettingConnection(oSetting=oSetting, bNoLogOut=bNoLogOut)
        return eRet

