# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.config                        import Config as kivyConfig
from kivy.clock                         import Clock

from ORCA.utils.Cookies import Var_DeleteCookie
from ORCA.ui.RaiseQuestion              import ShowQuestionPopUp
from ORCA.ui.ShowErrorPopUp             import ShowMessagePopUp
from ORCA.utils.Atlas                   import ClearAtlas
from ORCA.utils.typeconvert             import ToInt
from ORCA.utils.typeconvert             import ToBool
from ORCA.vars.Access                   import SetVar

from ORCA.Globals import Globals

__all__ = ['OrcaConfigParser_On_Setting_Change']


# noinspection PyUnusedLocal
def OrcaConfigParser_On_Setting_Change(config:kivyConfig, section:str, key:str, value:str) -> None:

    uSection:str = section
    uKey:str     = key
    uValue:str   = value

    # uValue = ToUnicode(value)

    match uSection:
        case 'ORCA':
            match uKey:
                case 'button_clear_atlas':      ClearAtlas()
                case 'startrepeatdelay':        Globals.fStartRepeatDelay = float(uValue)
                case 'longpresstime':           Globals.fLongPressTime = float(uValue)
                case 'contrepeatdelay':         Globals.fContRepeatDelay = float(uValue)
                case 'clockwithseconds':        Globals.bClockWithSeconds = (uValue == '1')
                case 'longdate':                Globals.bLongDate = (uValue == '1')
                case 'longday':                 Globals.bLongDay = (uValue == '1')
                case 'longmonth':               Globals.bLongMonth = (uValue == '1')
                case'checkfornetwork':          Globals.bConfigCheckForNetwork = (uValue == '1')
                case 'vibrate':                 Globals.bVibrate = (uValue == '1')
                case 'persistence_sleep':       Globals.bPersistence_OnSleep = (uValue == '1')
                case 'persistence_pagestart':   Globals.bPersistence_OnPageStart = (uValue == '1')
                case 'manage_onpause':          Globals.bManage_OnPause = (uValue == '1')
                case 'sleeptime':               SetVar(uVarName="SETTING_SLEEPTIME",oVarValue=uValue)
                case 'showdetailsresume':       SetVar(uVarName="SETTING_SHOWDETAILSRESUME",oVarValue=uValue)
                case 'sound_muteall':           Globals.oSound.bMute = (uValue == '1')
                case 'definition':              ShowQuestionPopUp(uTitle='$lvar(599)', uMessage='$lvar(5026)', fktYes=Globals.oApp.on_config_change_change_definition, uStringYes='$lvar(5001)', uStringNo='$lvar(5002)')
                case 'skin':                    Globals.oApp.ReStart()
                case 'button_installed_reps':   Globals.oDownLoadSettings.LoadDirect(uDirect=uValue, bForce=True)
                case 'button_show_powerstati':  Globals.oTheScreen.AddActionShowPageToQueue(uPageName='Page_PowerStati')
                case 'button_updateallreps':    Globals.oDownLoadSettings.UpdateAllInstalledRepositories(bForce=True, bOrcaUpdate=False)

                case 'button_notification':
                    uNotification = uValue.split('_')[-1]
                    Globals.oNotifications.SendNotification(uNotification=uNotification,**{'key':uKey,'value':uValue})
                case 'button_discover_rediscover':
                    if uValue == 'button_discover_rediscover':
                        Globals.oInterFaces.DiscoverAll()
                    else:
                        Globals.oInterFaces.DiscoverAll(bForce=True)
                case 'button_discover_results':
                    from ORCA.utils.Discover import cDiscover_List
                    Globals.oApp.oDiscoverList = cDiscover_List()
                    Globals.oApp.oDiscoverList.ShowList()
                case 'button_show_installationhint':
                    Var_DeleteCookie(uVarName='SHOWINSTALLATIONHINT', uPrefix=Globals.uDefinitionName)
                    Globals.oTheScreen.AddActionToQueue(aActions=[{'string': 'call', 'actionname': 'app_ShowInstallationHint'}])
                case 'showborders':
                    Globals.bShowBorders=not Globals.bShowBorders
                    Globals.oTheScreen.AddActionToQueue(aActions=[{'string': 'updatewidget *@*'}])
                case 'language':
                    # Changes the languages, reloads all strings and reloads the settings dialog
                    Globals.uLanguage = uValue
                    Globals.oApp.InitPathes()
                    Globals.oNotifications.SendNotification(uNotification='on_language_change')
                case 'locales':
                    Globals.uLocalesName = uValue
                    Globals.oTheScreen.LoadLocales()
                case 'button_configureinterface':
                    uButton,Globals.oTheScreen.uInterFaceToConfig,Globals.oTheScreen.uConfigToConfig=uValue.split(':')
                    Globals.oTheScreen.AddActionShowPageToQueue(uPageName='Page_InterfaceSettings')
                case 'button_configurescripts':
                    uAction:str
                    uScriptName:str
                    uAction,uScriptName = uValue.split(':')
                    if uAction == 'button_configure':
                        Globals.oTheScreen.uScriptToConfig = uScriptName
                        Globals.oTheScreen.AddActionShowPageToQueue(uPageName='Page_ScriptSettings')
                    elif uAction == 'button_run':
                        kwargs = {'caller': 'settings'}
                        Globals.oScripts.RunScript(uScriptName,**kwargs)
                case 'rootpath':
                    if not Globals.bInit:
                        Globals.oApp.close_settings()
                        Globals.oApp._app_settings = None
                        kivyConfig.write()
                        Clock.schedule_once(Globals.oApp.Init_ReadConfig, 0)
                    else:
                        ShowMessagePopUp(uMessage='$lvar(5011)')
                case 'button_changedefinitionsetting':
                    Globals.uDefinitionToConfigure = uValue[7:]
                    Globals.oTheScreen.AddActionShowPageToQueue(uPageName='Page_DefinitionSettings')
                    if uKey in Globals.oDefinitions.aDefinitionSettingVars:
                        SetVar(uVarName=uKey, oVarValue=uValue)
                case 'button_changedefinitionsetting':
                    Globals.uDefinitionToConfigure = uValue[7:]
                    Globals.oTheScreen.AddActionShowPageToQueue(uPageName='Page_DefinitionSettings')
                    if uKey in Globals.oDefinitions.aDefinitionSettingVars:
                        SetVar(uVarName = uKey, oVarValue = uValue)
                case _:
                    if uKey.startswith('soundvolume_'):
                        uSoundName = uKey[12:]
                        Globals.oSound.SetSoundVolume(SoundName=uSoundName,iValue=ToInt(uValue))
                        Globals.oSound.PlaySound(SoundName=uSoundName)
                    else:
                        pass
                        # ShowMessagePopUp(uMessage='$lvar(5011)')

        case _:
            pass

