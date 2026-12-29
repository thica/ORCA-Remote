# -*- coding: utf-8 -*-
# android_adb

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

from __future__                             import annotations
from typing                                 import TYPE_CHECKING
from typing                                 import Dict
from typing                                 import List
from typing                                 import Optional
from ORCA.interfaces.BaseInterface          import cBaseInterFace
from ORCA.interfaces.BaseInterfaceSettings  import cBaseInterFaceSettings
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.vars.Access                       import SetVar
from ORCA.vars.Access                       import GetVar
from ORCA.utils.FileName                    import cFileName
from ORCA.action.Action import cAction
from ORCA.actions.ReturnCode                import eReturnCode

from ORCA.Globals import Globals

'''

 Parts of the code based on the project

 https://github.com/google/python-adb/

'''


'''
<root>
  <repositorymanager>
    <entry>
      <name>Android adb</name>
      <description language='English'>Interface control Android devices by adb (TCP/IP)</description>
      <description language='German'>Interface um Android Geräte per adb (TCP/IP) zu steuern</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/interfaces/android_adb</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/interfaces/android_adb.zip</sourcefile>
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

        def __init__(self,oInterFace:cInterface):
            super().__init__(oInterFace)
            self.aIniSettings.uHost                       = 'discover'
            self.aIniSettings.uPort                       = '5555'
            self.aIniSettings.uFNCodeset                  = 'CODESET_android_adb_DEFAULT.xml'
            self.aIniSettings.fTimeOut                    = 2.0
            self.aIniSettings.fUserCancelBlockTime        = 10.0
            self.aIniSettings.iTimeToClose                = -1
            self.aIniSettings.iRetryCount                 = 1
            self.aIniSettings.bNeedsPause                   = True
            self.aIniSettings.bNeedsRestore                 = True
            self.aIniSettings.uDiscoverScriptName         = 'discover_upnp'
            self.aIniSettings.uParseResultOption          = 'store'
            self.aIniSettings.fDISCOVER_UPNP_timeout      = 5.0
            self.aIniSettings.uDISCOVER_UPNP_models       = '[]'
            self.aIniSettings.uDISCOVER_UPNP_servicetypes = 'urn:dial-multiscreen-org:service:dial:1'
            self.aIniSettings.uDISCOVER_UPNP_manufacturer = ''
            self.aIniSettings.uDISCOVER_UPNP_prettyname   = ''
            self.oDevice                                  = None

        def LoadHelper(self):

            # Load the helper
            if TYPE_CHECKING:
                from interfaces.android_adb.adb_helper import cADB_Helper
                self.oDevice = cADB_Helper()
            else:
                oFn_Adb_Helper = cFileName(self.oInterFace.oPathMyCode) + 'adb_helper.py'
                oModule = Globals.oModuleLoader.LoadModule(oFnModule=oFn_Adb_Helper,uModuleName='adb_helper')
                self.oDevice = oModule.GetClass('cADB_Helper')()

        def ReadAction(self,oAction:cAction) -> None:
            super().ReadAction(oAction)
            oAction.uParams      = oAction.dActionPars.get('params','')

        def Disconnect(self) -> bool:
            if not self.bIsConnected:
                return super().Disconnect()
            try:
                self.oDevice.Close()
                return super().Disconnect()
            except Exception as e:
                self.ShowError(uMsg='Can\'t disconnect:'+self.aIniSettings.uHost+':'+self.aIniSettings.uPort,oException=e)
                return super().Disconnect()

        def Connect(self) -> bool:

            if not super().Connect():
                return False

            if self.aIniSettings.uHost=='':
                return False

            if self.oDevice is None:
                self.LoadHelper()

            # the user cancelled the confirmation on the device: no connect (would ask the user again) for the configured time
            if self.oDevice.ConsumeUserCancel(uConfigName=self.uConfigName):
                self.SetOnErrorFor(fSeconds=self.aIniSettings.fUserCancelBlockTime)
                return False

            try:
                self.oDevice.Connect(uHost=self.aIniSettings.uHost, uPort=self.aIniSettings.uPort,fTimeOut=self.aIniSettings.fTimeOut, uInterFaceName=self.oInterFace.uObjectName, uConfigName=self.uConfigName)
                self.oInterFace.oObjectConfig.WriteDefinitionConfigPar(uSectionName = self.uSection, uVarName= 'OldDiscoveredIP', uVarValue = self.aIniSettings.uHost)
                self.bIsConnected=True
                return self.bIsConnected
            except Exception as e:
                # waiting for the user confirmation on the device: no error popup, the user sees the confirmation dialog
                if self.oDevice.IsWaitingForUserConfirmation(uConfigName=self.uConfigName):
                    self.ShowDebug(uMsg='Waiting for the user confirmation on the device: '+self.aIniSettings.uHost+':'+self.aIniSettings.uPort)
                    self.bOnError=True
                    return False
                if hasattr(e,"errno"):
                    # noinspection Mypy
                    if e.errno==10051:
                        self.bOnError=True
                        self.ShowWarning(uMsg='Can\'t connect (No Network):'+self.aIniSettings.uHost+':'+self.aIniSettings.uPort)
                        return False
                self.ShowError(uMsg='Can\'t connect:'+self.aIniSettings.uHost+':'+self.aIniSettings.uPort,oException=e)
                self.bOnError=True
                return False

        def OnRestore(self,  bForce:bool=False) -> None:
            self.oDevice = None
            self.bIsConnected=False

    def __init__(self):
        cInterFaceSettings = self.cInterFaceSettings
        super().__init__()
        self.dSettings:Dict                             = {}
        self.oSetting:Optional[cInterFaceSettings]      = None
        self.aDiscoverScriptsBlackList:List[str]        = ['iTach (Global Cache)','Keene Kira','ELVMAX']

    def Init(self, uObjectName:str, oFnObject:Optional[cFileName]=None) -> None:
        """ Initializes the Interface

        :param str uObjectName: unicode : Name of the interface
        :param cFileName oFnObject: The Filename of the interface
        """

        super().Init(uObjectName=uObjectName,oFnObject=oFnObject)
        self.oObjectConfig.dDefaultSettings['Host']['active']                        = 'enabled'
        self.oObjectConfig.dDefaultSettings['Port']['active']                        = 'enabled'
        self.oObjectConfig.dDefaultSettings['FNCodeset']['active']                   = 'enabled'
        self.oObjectConfig.dDefaultSettings['TimeOut']['active']                     = 'enabled'
        self.oObjectConfig.dDefaultSettings['TimeToClose']['active']                 = 'enabled'
        self.oObjectConfig.dDefaultSettings['RetryCount']['active']                  = 'enabled'
        self.oObjectConfig.dDefaultSettings['DisableInterFaceOnError']['active']     = 'enabled'
        self.oObjectConfig.dDefaultSettings['DiscoverSettingButton']['active']       = 'enabled'
        self.oObjectConfig.dDefaultSettings['RetryCount']['active']                  = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsPause']['active']                  = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsRestore']['active']                = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsResume']['active']                 = 'enabled'


    def GetConfigJSON(self) -> Dict:
        dRet:Dict = super().GetConfigJSON()
        dAdd:Dict = {'UserCancelBlockTime': {'active': 'enabled', 'order': 19, 'type': 'numericfloat', 'title': '$lvar(IFACE_ANDROID_ADB_3)', 'desc': '$lvar(IFACE_ANDROID_ADB_4)', 'section': '$var(ObjectConfigSection)', 'key': 'UserCancelBlockTime', 'default': '10.0'}}
        dRet.update(dAdd)
        return dRet

    def DeInit(self,**kwargs) -> None:
        super().DeInit(**kwargs)
        for uSettingName in self.dSettings:
            self.dSettings[uSettingName].DeInit()

    def SendCommand(self,oAction:cAction,oSetting:cInterFaceSettings,uRetVar:str,bNoLogOut:bool=False) -> eReturnCode:
        super().SendCommand(oAction=oAction,oSetting=oSetting,uRetVar=uRetVar,bNoLogOut=bNoLogOut)

        iTryCount:int    = 0
        eRet:eReturnCode = eReturnCode.Success
        uTmpVar2:str     = ''

        if oAction.dActionPars.get('commandname') == 'send_string':
            uTmpVar:str  = GetVar(uVarName = 'inputstring')
            uTmpVar2     = uTmpVar
            uTmpVar      = uTmpVar.replace(' ','%s')
            SetVar(uVarName = 'inputstring',oVarValue = uTmpVar)

        uRetVar          = ReplaceVars(uRetVar)
        oSetting.uRetVar = uRetVar

        if uRetVar!="":
            oAction.uGlobalDestVar=uRetVar

        # noinspection PyUnresolvedReferences
        uParams = oSetting.GetContextVarComplete(uVarName=oAction.uParams)

        while iTryCount<oSetting.aIniSettings.iRetryCount:
            iTryCount+=1
            if iTryCount>1:
                oSetting.Disconnect()
            oSetting.Connect()
            if oSetting.bIsConnected:
                try:
                    self.ShowDebug(uMsg=f'Sending adb command: {oAction.uCmd}:{uParams}')
                    oMethod = getattr(oSetting.oDevice, oAction.uCmd)
                    oResult = oMethod(uParams)
                    uCmd,uRetVal=self.ParseResult(oAction,oResult,oSetting)
                    self.ShowDebug(uMsg='Parsed Response:'+uRetVal)
                    if not uRetVar=='':
                        uRetVal=uRetVal.replace('\n','')
                        uRetVal=uRetVal.replace('\r','')
                        SetVar(uVarName = uRetVar, oVarValue = uRetVal)

                    self.ShowDebug(uMsg='Result:'+str( oResult))
                    break
                except Exception as e:
                    self.ShowError(uMsg='can\'t Send Message',uParConfigName=oSetting.uConfigName,oException=e)
                    eRet=eReturnCode.Error
                    # the connection is unusable after an error (eg. a read timeout): it is closed, so that the next command connects again
                    oSetting.Disconnect()
            else:
                oSetting.bIsConnected=False

        if oAction.dActionPars.get('commandname') =='send_string':
            SetVar(uVarName = 'inputstring', oVarValue = uTmpVar2)

        self.CloseSettingConnection(oSetting=oSetting, bNoLogOut=bNoLogOut)
        return eRet

    # import socket
    # import subprocess
    # import time
    # from concurrent.futures import ThreadPoolExecutor, as_completed
    #
    # # --- KONFIGURATION ---
    # ZIEL_IP = "192.168.1.174"
    # ADB_PATH = "C:\PortableApps\ADB\Latest Google\adb.exe"
    #
    # def run_adb(args):
    #     """Führt einen ADB-Befehl aus und gibt die Ausgabe zurück."""
    #     try:
    #         result = subprocess.run(
    #             [ADB_PATH] + args, capture_output=True, text=True, check=False
    #         )
    #         return result.stdout
    #     except FileNotFoundError:
    #         print(
    #             f"FEHLER: ADB wurde unter '{ADB_PATH}' nicht gefunden. Bitte Pfad prüfen."
    #         )
    #         return ""
    #
    # def check_device_connected(target):
    #     """Prüft, ob das Zielgerät in der ADB-Geräteliste als 'device' geführt wird."""
    #     output = run_adb(["devices"])
    #     for line in output.splitlines():
    #         if target in line and "device" in line:
    #             return True
    #     return False
    #
    # def apply_settings(target):
    #     """Führt die Display- und Systemeinstellungen auf dem verbundenen Gerät aus."""
    #     print("Konfiguriere Display-Modus...")
    #     # Da mehrere Geräte verbunden sein könnten, steuern wir das Gerät gezielt über '-s' an
    #     run_adb(["-s", target, "shell", "settings", "put", "global", "stay_on_while_plugged_in", "7"])
    #     run_adb(["-s", target, "shell", "settings", "put", "system", "motion_pick_up", "1"])
    #     run_adb(["-s", target, "shell", "input", "keyevent", "KEYCODE_SLEEP"])
    #     print("ERFOLG: Einstellungen erfolgreich angewendet!")
    #
    # def check_port(ip, port):
    #     """Prüft per TCP-Socket, ob ein Port offen ist (Timeout: 15 Millisekunden)."""
    #     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    #         s.settimeout(0.015)  # Entspricht etwa dem 12ms-Wait aus dem Originalskript
    #         try:
    #             s.connect((ip, port))
    #             return port
    #         except (socket.timeout, ConnectionRefusedError):
    #             return None
    #
    # def main():
    #     print(f"Starte ADB-Verbindungsprozess für {ZIEL_IP}...")
    #
    #     # ADB-Server zurücksetzen
    #     run_adb(["kill-server"])
    #     run_adb(["start-server"])
    #     time.sleep(3)
    #
    #     # 1. Versuch: Standard-Port 5555 prüfen
    #     print("Versuche direkte Verbindung über Port 5555...")
    #     target_default = f"{ZIEL_IP}:5555"
    #     run_adb(["connect", target_default])
    #     time.sleep(1)
    #
    #     if check_device_connected(target_default):
    #         print("ERFOLG: Bereits über Port 5555 verbunden!")
    #         apply_settings(target_default)
    #         return
    #
    #     # 2. Versuch: Dynamischen Port suchen (Multithreading für maximale Geschwindigkeit)
    #     print("Kein Gerät auf Port 5555 gefunden. Scanne Netzwerk nach dynamischem Port...")
    #     open_ports = []
    #
    #     # Verwende einen ThreadPool, um den Scan von 35.535 Ports drastisch zu beschleunigen
    #     with ThreadPoolExecutor(max_workers=200) as executor:
    #         futures = [
    #             executor.submit(check_port, ZIEL_IP, port)
    #             for port in range(30000, 65536)
    #         ]
    #         for future in as_completed(futures):
    #             port = future.result()
    #             if port:
    #                 open_ports.append(port)
    #
    #     # Offene Ports auf echten ADB-Dienst prüfen
    #     found_target = None
    #     for port in sorted(open_ports):
    #         print(f"Port {port} ist offen. Prüfe auf ADB-Dienst...")
    #         test_target = f"{ZIEL_IP}:{port}"
    #
    #         run_adb(["connect", test_target])
    #         time.sleep(0.25)
    #
    #         if check_device_connected(test_target):
    #             print(f"Echten ADB-Port gefunden: {port}!")
    #             found_target = test_target
    #             break
    #         else:
    #             run_adb(["disconnect", test_target])
    #
    #     # Auswertung des Scans
    #     if found_target:
    #         # Hier wurde die Änderung vorgenommen: Der Port wird NICHT auf 5555 umgestellt.
    #         # Wir arbeiten stattdessen direkt mit dem gefundenen dynamischen Port weiter.
    #         apply_settings(found_target)
    #     else:
    #         print(
    #             "FEHLER: Es wurde kein offener ODER autorisierter ADB-Port gefunden."
    #         )
    #         print("Bitte prüfen: 1. Selbes WLAN? 2. Kabelloses Debugging aktiv?")
    #         input("\nDrücken Sie Enter, um das Fenster zu schließen...")
    #
    # if __name__ == "__main__":
    #     main()


