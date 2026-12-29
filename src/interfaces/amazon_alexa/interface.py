# -*- coding: utf-8 -*-
# amazon_alexa

# SPDX-FileCopyrightText: 2026-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Unofficial interface to Amazon Alexa: sends text commands to Echo devices, as if they were spoken,
and api commands (player control, speak, do not disturb). Reads the player status
The Amazon communication is in alexa_helper.py
"""

from __future__                             import annotations
from typing                                 import TYPE_CHECKING
from typing                                 import Dict
from typing                                 import List
from typing                                 import Optional
from functools                              import partial

import json

from kivy.clock                             import Clock
from kivy.core.clipboard                    import Clipboard
from kivy.config                            import ConfigParser as KivyConfigParser

from ORCA.interfaces.BaseInterface          import cBaseInterFace
from ORCA.interfaces.BaseInterfaceSettings  import cBaseInterFaceSettings
from ORCA.interfaces.InterfaceConfig        import cInterFaceConfig
from ORCA.ui.RaiseQuestion                  import ShowQuestionPopUp
from ORCA.ui.ShowErrorPopUp                 import ShowMessagePopUp
from ORCA.ui.InputKeyboard                  import ShowKeyBoard
from ORCA.ui.InputKeyboard                  import cInputKeyboard
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.vars.Access                       import SetVar
from ORCA.utils.FileName                    import cFileName
from ORCA.action.Action                     import cAction
from ORCA.actions.ReturnCode                import eReturnCode

from ORCA.Globals import Globals

if TYPE_CHECKING:
    from interfaces.amazon_alexa.alexa_helper import cAlexaAccount

'''
<root>
  <repositorymanager>
    <entry>
      <name>Amazon Alexa</name>
      <description language='English'>Unofficial interface to send text commands to Amazon Alexa (Echo) devices</description>
      <description language='German'>Inoffizielles Interface, um Textbefehle an Amazon Alexa (Echo) Geräte zu senden</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/interfaces/amazon_alexa</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/interfaces/amazon_alexa.zip</sourcefile>
          <targetpath>interfaces</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

iTextCommandCount:int = 30
# the default of text command n is the language string IFACE_AMAZON_ALEXA_(110+n), if it exists
iTextCommandLanguageBase:int = 110


def GetLanguageDefault(*, uId:str, uFallback:str) -> str:
    """ Returns a language string as default value, or the fallback, if the language string does not exist """
    uText:Optional[str] = Globals.oLanguage.dIDToString.get(uId)
    if uText is None:
        return uFallback
    return uText


class cAlexaInterFaceConfig(cInterFaceConfig):
    """ Adds the handling of the login / logout buttons to the interface config """

    def On_ConfigChange(self, oSettings, oConfig:KivyConfigParser, uSection:str, uKey:str, uValue:str) -> None:
        if uKey == 'AmazonAccount':
            if uValue == 'button_alexa_login':
                self.oObject.StartLogin(uConfigName=uSection)
            elif uValue == 'button_alexa_logout':
                self.oObject.Logout()
            return
        super().On_ConfigChange(oSettings, oConfig, uSection, uKey, uValue)


class cInterface(cBaseInterFace):

    class cInterFaceSettings(cBaseInterFaceSettings):

        def __init__(self,oInterFace:cInterface):
            super().__init__(oInterFace)
            self.aIniSettings.uHost                       = 'amazon'
            self.aIniSettings.uFNCodeset                  = 'CODESET_amazon_alexa_DEFAULT.xml'
            # a new configuration starts with the first device of the stored device list, which is not mute ('first', if there is no list)
            self.aIniSettings.uDeviceName                 = oInterFace.GetDefaultDeviceName()
            # domain, locale and the first text commands depend on the ORCA language: a new configuration starts with working commands
            self.aIniSettings.uAmazonDomain               = GetLanguageDefault(uId='IFACE_AMAZON_ALEXA_100', uFallback='com')
            self.aIniSettings.uLocale                     = GetLanguageDefault(uId='IFACE_AMAZON_ALEXA_101', uFallback='en-US')
            self.aIniSettings.iTimeToClose                = -1
            for i in range(1, iTextCommandCount + 1):
                self.aIniSettings[f'TextCommand{i}']      = GetLanguageDefault(uId=f'IFACE_AMAZON_ALEXA_{iTextCommandLanguageBase + i}', uFallback='')

        def ReadConfigFromIniFile(self,*,uConfigName:str) -> None:
            super().ReadConfigFromIniFile(uConfigName=uConfigName)
            # once per app run: loads the device list in the background, so the device selection in the settings is up to date
            self.oInterFace.GetAccount().RefreshDeviceListOnce(uDomain=self.aIniSettings.uAmazonDomain, uLocale=self.aIniSettings.uLocale)

        def ReadAction(self,oAction:cAction) -> None:
            super().ReadAction(oAction)
            oAction.uParams = oAction.dActionPars.get('params','')

        def Connect(self) -> bool:
            if not super().Connect():
                return False
            if not self.oInterFace.GetAccount().IsLoggedIn():
                self.ShowWarning(uMsg='Not logged in at Amazon, please log in (interface settings)')
                self.oInterFace.ShowLoginRequired()
                self.bIsConnected = False
                return False
            self.bIsConnected = True
            return True

        def OnCommandErrorThread(self, uMsg:str, bLoginRequired:bool, bRateLimit:bool=False) -> None:
            """ Called by the worker thread: hands over to the main thread """
            Clock.schedule_once(partial(self.OnCommandError, uMsg, bLoginRequired, bRateLimit))

        # noinspection PyUnusedLocal
        def OnCommandError(self, uMsg:str, bLoginRequired:bool, bRateLimit:bool, *largs) -> None:
            self.ShowError(uMsg='Can\'t send command: ' + uMsg)
            if bRateLimit:
                ShowMessagePopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage='$lvar(IFACE_AMAZON_ALEXA_22)')
            if bLoginRequired:
                self.bIsConnected = False
                self.oInterFace.ShowLoginRequired()

        def OnRestore(self, bForce:bool=False) -> None:
            self.bIsConnected = False

        def OnPlayerStatusErrorThread(self, uMsg:str, bLoginRequired:bool, bRateLimit:bool=False) -> None:
            """ Called by the worker thread: hands over to the main thread """
            Clock.schedule_once(partial(self.OnPlayerStatusError, uMsg, bLoginRequired))

        # noinspection PyUnusedLocal
        def OnPlayerStatusError(self, uMsg:str, bLoginRequired:bool, *largs) -> None:
            # the status is read periodically: no popup, only the log (and the login hint once)
            self.ShowWarning(uMsg='Can\'t read the player status: ' + uMsg)
            if bLoginRequired:
                self.bIsConnected = False
                self.oInterFace.ShowLoginRequired()

        def OnPlayerStatusThread(self, uVarPrefix:str, uRetVar:str, dStatus:Dict) -> None:
            """ Called by the worker thread: hands over to the main thread """
            Clock.schedule_once(partial(self.OnPlayerStatus, uVarPrefix, uRetVar, dStatus))

        # noinspection PyUnusedLocal
        def OnPlayerStatus(self, uVarPrefix:str, uRetVar:str, dStatus:Dict, *largs) -> None:
            """ Sets the vars <prefix>_STATE, _TITLE, _ARTIST, _ALBUM, _PROVIDER, _VOLUME, _MUTED and the return var (volume) """
            for uKey in dStatus:
                SetVar(uVarName=f'{uVarPrefix}_{uKey.upper()}', oVarValue=dStatus[uKey])
            if uRetVar != '' and dStatus.get('volume', '') != '':
                SetVar(uVarName=uRetVar, oVarValue=dStatus['volume'])

    def __init__(self):
        cInterFaceSettings = self.cInterFaceSettings
        super().__init__()
        self.dSettings:Dict                         = {}
        self.oSetting:Optional[cInterFaceSettings]  = None
        self.oAccount:Optional[cAlexaAccount]       = None
        self.uLoginConfigName:str                   = ''
        self.bLoginHintShown:bool                   = False
        self.oInputKeyboard:Optional[cInputKeyboard] = None

    def Init(self, uObjectName:str, oFnObject:Optional[cFileName]=None) -> None:
        super().Init(uObjectName=uObjectName,oFnObject=oFnObject)
        # own config class, which handles the login / logout buttons
        self.oObjectConfig = cAlexaInterFaceConfig(self)
        self.oObjectConfig.Init()
        self.oObjectConfig.dDefaultSettings['FNCodeset']['active']                   = 'enabled'
        self.oObjectConfig.dDefaultSettings['DisableInterFaceOnError']['active']     = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsPause']['active']                  = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsRestore']['active']                = 'enabled'
        self.oObjectConfig.dDefaultSettings['NeedsResume']['active']                 = 'enabled'

    def GetAccount(self) -> cAlexaAccount:
        """ Loads the helper module (once) and returns the account singleton """
        if self.oAccount is None:
            if TYPE_CHECKING:
                from interfaces.amazon_alexa.alexa_helper import GetAlexaAccount
                self.oAccount = GetAlexaAccount()
            else:
                oFn_Helper = cFileName(self.oPathMyCode) + 'alexa_helper.py'
                oModule = Globals.oModuleLoader.LoadModule(oFnModule=oFn_Helper,uModuleName='alexa_helper')
                self.oAccount = oModule.GetClass('GetAlexaAccount')()
        return self.oAccount

    def GetConfigJSON(self) -> Dict:
        dRet:Dict = super().GetConfigJSON()
        dAdd:Dict = {'AmazonAccount': {'active': 'enabled', 'order': 1, 'type': 'buttons',       'title': '$lvar(IFACE_AMAZON_ALEXA_1)',  'desc': '$lvar(IFACE_AMAZON_ALEXA_2)',  'section': '$var(ObjectConfigSection)', 'key': 'AmazonAccount',
                                       'buttons': [{'title': '$lvar(IFACE_AMAZON_ALEXA_3)', 'id': 'button_alexa_login'}, {'title': '$lvar(IFACE_AMAZON_ALEXA_4)', 'id': 'button_alexa_logout'}]},
                     'DeviceName':    {'active': 'enabled', 'order': 2, 'type': 'scrolloptions', 'title': '$lvar(IFACE_AMAZON_ALEXA_14)', 'desc': '$lvar(IFACE_AMAZON_ALEXA_15)', 'section': '$var(ObjectConfigSection)', 'key': 'DeviceName',   'default': 'first',
                                       'options': ['$var(AlexaDeviceList)']},
                     'AmazonDomain':  {'active': 'enabled', 'order': 3, 'type': 'scrolloptions', 'title': '$lvar(IFACE_AMAZON_ALEXA_16)', 'desc': '$lvar(IFACE_AMAZON_ALEXA_17)', 'section': '$var(ObjectConfigSection)', 'key': 'AmazonDomain', 'default': 'com',
                                       'options': ['de', 'com', 'co.uk', 'fr', 'it', 'es', 'nl', 'ca', 'com.au', 'co.jp', 'in', 'com.br', 'com.mx']},
                     'Locale':        {'active': 'enabled', 'order': 4, 'type': 'string',        'title': '$lvar(IFACE_AMAZON_ALEXA_18)', 'desc': '$lvar(IFACE_AMAZON_ALEXA_19)', 'section': '$var(ObjectConfigSection)', 'key': 'Locale',       'default': 'en-US'},
                    }
        for i in range(1, iTextCommandCount + 1):
            dAdd[f'TextCommand{i}'] = {'active': 'enabled', 'order': 19 + i, 'type': 'string', 'title': f'$lvar(IFACE_AMAZON_ALEXA_20) {i}', 'desc': '$lvar(IFACE_AMAZON_ALEXA_21)', 'section': '$var(ObjectConfigSection)', 'key': f'TextCommand{i}', 'default': ''}
        dRet.update(dAdd)
        return dRet

    def CreateCodesetListJSONString(self) -> str:
        """ Called before each build of the settings page: sets the device list for the setting DeviceName as well """
        SetVar(uVarName='AlexaDeviceList', oVarValue=self.CreateDeviceListJSONString())
        return super().CreateCodesetListJSONString()

    def GetDeviceOptionNames(self) -> List[str]:
        """ The stored device names for the device selection, mute devices with a marker """
        aRet:List[str] = []
        uMuteSuffix:str = ' (' + ReplaceVars('$lvar(IFACE_AMAZON_ALEXA_23)') + ')'
        for dDevice in self.GetAccount().GetDeviceList():
            if dDevice.get('mute', False):
                aRet.append(dDevice.get('name', '') + uMuteSuffix)
            else:
                aRet.append(dDevice.get('name', ''))
        return aRet

    def GetDefaultDeviceName(self) -> str:
        """ The first device, which is not mute, else the first device. 'first', if there is no stored device list """
        aDevices:List[Dict] = self.GetAccount().GetDeviceList()
        aNames:List[str]    = self.GetDeviceOptionNames()
        for i in range(len(aDevices)):
            if not aDevices[i].get('mute', False):
                return aNames[i]
        if len(aNames) > 0:
            return aNames[0]
        return 'first'

    def CreateDeviceListJSONString(self) -> str:
        """ The device names for the JSON options list (without the outer quotes, as the codeset list). 'first', if there is no list yet """
        aNames:List[str] = self.GetDeviceOptionNames()
        if len(aNames) == 0:
            return 'first'
        return '","'.join(aNames)

    def DeInit(self,**kwargs) -> None:
        super().DeInit(**kwargs)
        for uSettingName in self.dSettings:
            self.dSettings[uSettingName].DeInit()

    # ---- login ----

    def StartLogin(self, *, uConfigName:str) -> None:
        """ Creates the login link, copies it to the clipboard and shows the instructions """
        self.uLoginConfigName = uConfigName
        # a pending login keeps its link: the clipboard might already hold the address of the final page
        bPending:bool = self.GetAccount().HasPendingLogin()
        uUrl:str = self.GetAccount().LoginStart()
        if bPending:
            self.ShowDebug(uMsg='Login: pending login reused, clipboard not changed')
        else:
            try:
                Clipboard.copy(uUrl)
            except Exception as e:
                self.ShowWarning(uMsg=f'Can\'t copy the login link to the clipboard: {str(e)}')
        # the link as file as well: helps, if the login is done on an other device
        try:
            oFnLink:cFileName = cFileName(Globals.oPathUserDownload) + 'alexa_login_link.txt'
            with open(oFnLink.string, 'w', encoding='utf-8') as oFile:
                oFile.write(uUrl)
        except Exception as e:
            self.ShowWarning(uMsg=f'Can\'t write the login link file: {str(e)}')
        # the language text uses \n as line break
        uMessage:str = ReplaceVars('$lvar(IFACE_AMAZON_ALEXA_6)').replace('\\n', '\n')
        ShowQuestionPopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage=uMessage + '\n\n' + uUrl,
                          fktYes=self.AskFinalUrl, uStringYes='$lvar(IFACE_AMAZON_ALEXA_7)', uStringNo='$lvar(5009)')

    def AskFinalUrl(self) -> None:
        """ Asks for the address of the final page after the login """
        # if the clipboard already holds the address of the final page, it is preset
        uPreset:str = ''
        try:
            uClipboard:str = Clipboard.paste()
            if self.GetAccount().IsFinalPageAddress(uClipboard):
                uPreset = uClipboard.strip()
                self.ShowDebug(uMsg='Login: address of the final page taken from the clipboard')
        except Exception as e:
            self.ShowDebug(uMsg=f'Login: can\'t read the clipboard: {str(e)}')
        SetVar(uVarName='ALEXA_LOGIN_FINALURL', oVarValue=uPreset)
        # the reference must be kept: the keyboard notifies by the Clock, which holds only a weak reference
        self.oInputKeyboard = ShowKeyBoard(uDestVar='ALEXA_LOGIN_FINALURL', oFktNotify=self.OnFinalUrl, uTitle=ReplaceVars('$lvar(IFACE_AMAZON_ALEXA_9)'))

    def OnFinalUrl(self, uFinalUrl:str) -> None:
        """ Registers ORCA at Amazon with the code from the address of the final page (in the worker thread) """
        if self.GetAccount().IsLoginLink(uFinalUrl):
            self.ShowWarning(uMsg='Login: the login link has been entered instead of the address of the final page')
            ShowMessagePopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage=ReplaceVars('$lvar(IFACE_AMAZON_ALEXA_8)').replace('\\n', '\n'))
            return
        self.ShowDebug(uMsg='Login: address of the final page received, registering at Amazon')
        oSetting:cBaseInterFaceSettings = self.GetSettingObjectForConfigName(uConfigName=self.uLoginConfigName)
        self.GetAccount().LoginFinish(uFinalUrl=uFinalUrl, uDomain=oSetting.aIniSettings.uAmazonDomain, fktResult=self.OnLoginResultThread)

    def OnLoginResultThread(self, bOk:bool, uInfo:str) -> None:
        """ Called by the worker thread: hands over to the main thread """
        Clock.schedule_once(partial(self.OnLoginResult, bOk, uInfo))

    # noinspection PyUnusedLocal
    def OnLoginResult(self, bOk:bool, uInfo:str, *largs) -> None:
        if bOk:
            self.ShowInfo(uMsg=f'Logged in at Amazon, registered as device "{uInfo}"')
            self.bLoginHintShown = False
            for uSettingName in self.dSettings:
                self.dSettings[uSettingName].bOnError      = False
                self.dSettings[uSettingName].fOnErrorUntil = 0.0
            # loads and stores the Echo device names for the device selection in the settings
            oSetting:cBaseInterFaceSettings = self.GetSettingObjectForConfigName(uConfigName=self.uLoginConfigName)
            self.GetAccount().RefreshDeviceList(uDomain=oSetting.aIniSettings.uAmazonDomain, uLocale=oSetting.aIniSettings.uLocale)
            ShowMessagePopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage=ReplaceVars('$lvar(IFACE_AMAZON_ALEXA_10)') + ' ' + uInfo)
        else:
            self.ShowError(uMsg='Login at Amazon failed: ' + uInfo)
            ShowMessagePopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage=ReplaceVars('$lvar(IFACE_AMAZON_ALEXA_11)') + ' ' + uInfo)

    def Logout(self) -> None:
        self.GetAccount().Logout()
        for uSettingName in self.dSettings:
            self.dSettings[uSettingName].bIsConnected = False
        ShowMessagePopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage='$lvar(IFACE_AMAZON_ALEXA_12)')

    def ShowLoginRequired(self) -> None:
        """ Tells the user once per app run, that a login is required """
        if not self.bLoginHintShown:
            self.bLoginHintShown = True
            ShowMessagePopUp(uTitle='$lvar(IFACE_AMAZON_ALEXA_5)', uMessage='$lvar(IFACE_AMAZON_ALEXA_13)')

    # ---- commands ----

    def SendCommand(self,oAction:cAction,oSetting:cInterFaceSettings,uRetVar:str,bNoLogOut:bool=False) -> eReturnCode:
        super().SendCommand(oAction=oAction,oSetting=oSetting,uRetVar=uRetVar,bNoLogOut=bNoLogOut)

        uCmd:str    = oAction.uCmd
        uParams:str = oSetting.GetContextVarComplete(uVarName=oAction.uParams)

        # commands, which do not need a login
        if uCmd == 'LoginStart':
            self.StartLogin(uConfigName=oSetting.uConfigName)
            return eReturnCode.Success
        if uCmd == 'LoginFinish':
            self.uLoginConfigName = oSetting.uConfigName
            self.OnFinalUrl(uParams)
            return eReturnCode.Success
        if uCmd == 'Logout':
            self.Logout()
            return eReturnCode.Success

        oSetting.Connect()
        if not oSetting.bIsConnected:
            self.ShowWarning(uMsg=f'Nothing done, not connected! ->[{oAction.uActionName}]', uParConfigName=oSetting.uConfigName)
            return eReturnCode.Error

        if uCmd == 'TextCommand':
            if uParams.strip() == '':
                self.ShowDebug(uMsg=f'Empty text command, nothing sent ->[{oAction.uActionName}]', uParConfigName=oSetting.uConfigName)
                return eReturnCode.Success
            self.ShowDebug(uMsg=f'Sending text command: {uParams}', uParConfigName=oSetting.uConfigName)
            self.GetAccount().SendTextCommand(uText=uParams, uDeviceName=oSetting.aIniSettings.uDeviceName, uDomain=oSetting.aIniSettings.uAmazonDomain,
                                              uLocale=oSetting.aIniSettings.uLocale, fktError=oSetting.OnCommandErrorThread)
            return eReturnCode.Success

        if uCmd == 'ApiCommand':
            # params: <api>|<json>, eg np/command|{"type":"PauseCommand"}
            uApi:str  = uParams
            uJson:str = '{}'
            if '|' in uParams:
                uApi, uJson = uParams.split('|', 1)
            try:
                dParams:Dict = json.loads(uJson)
            except Exception as e:
                self.ShowError(uMsg=f'Invalid json in the api command [{uParams}]: {str(e)} ->[{oAction.uActionName}]', uParConfigName=oSetting.uConfigName)
                return eReturnCode.Error
            if not isinstance(dParams, dict):
                self.ShowError(uMsg=f'The api command needs a json object [{uParams}] ->[{oAction.uActionName}]', uParConfigName=oSetting.uConfigName)
                return eReturnCode.Error
            self.ShowDebug(uMsg=f'Sending api command: {uApi.strip()} {json.dumps(dParams, ensure_ascii=False)}', uParConfigName=oSetting.uConfigName)
            self.GetAccount().SendApiCommand(uApi=uApi.strip(), dParams=dParams, uDeviceName=oSetting.aIniSettings.uDeviceName, uDomain=oSetting.aIniSettings.uAmazonDomain,
                                             uLocale=oSetting.aIniSettings.uLocale, fktError=oSetting.OnCommandErrorThread)
            return eReturnCode.Success

        if uCmd == 'GetPlayerStatus':
            # params: the prefix of the result vars. The result comes later (worker thread): widgets are updated by var links
            uVarPrefix:str = uParams.strip()
            if uVarPrefix == '':
                uVarPrefix = 'ALEXA_PLAYER'
            self.GetAccount().GetPlayerStatus(uDeviceName=oSetting.aIniSettings.uDeviceName, uDomain=oSetting.aIniSettings.uAmazonDomain, uLocale=oSetting.aIniSettings.uLocale,
                                              fktResult=partial(oSetting.OnPlayerStatusThread, uVarPrefix, uRetVar), fktError=oSetting.OnPlayerStatusErrorThread)
            return eReturnCode.Success

        self.ShowError(uMsg=f'Unknown command: {uCmd}', uParConfigName=oSetting.uConfigName)
        return eReturnCode.Error
