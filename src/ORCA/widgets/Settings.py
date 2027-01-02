# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                     import annotations
from typing                         import TYPE_CHECKING
from typing                         import Dict
from typing                         import Union
from kivy.uix.widget                import Widget
from kivy.config                    import ConfigParser
from xml.etree.ElementTree          import Element
from random                         import random
from functools                      import partial
from kivy.uix.settings              import Settings
from kivy.uix.settings              import SettingsWithSidebar
from kivy.uix.settings              import SettingsWithSpinner
from kivy.uix.spinner               import Spinner
from kivy.clock                     import Clock
from kivy.logger                    import Logger
from ORCA.settings.SettingChanges   import OrcaConfigParser_On_Setting_Change
from ORCA.settings.AppSettings      import BuildSettingsStringPowerStatus
from ORCA.settings.setttingtypes.Public import RegisterSettingTypes
from ORCA.utils.LogError            import LogError
from ORCA.utils.XML                 import GetXMLTextAttribute
from ORCA.vars.Replace              import ReplaceVars
from ORCA.vars.Access               import SetVar
from ORCA.vars.Actions              import Var_Invert
from ORCA.widgets.FileViewer        import cWidgetFileViewer
from ORCA.interfaces.BaseInterface  import cBaseInterFace
from ORCA.scripts.BaseScript        import cBaseScript
from ORCA.Globals                   import Globals

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetSettings']


class cWidgetSettings(cWidgetFileViewer):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-SETTINGS
    WikiDoc:TOCTitle:Settings
    = SETTINGS =

    The Settings widget shows various settings dialogs. This is a more like internal widget

    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "SETTINGS". Capital letters!
    |-
    |settingstype
    |Type of the setting, could be
    * interface
    * script
    * download
    * orca
    * definition
    |}</div>

    Below you see an example for a settings widget
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name='definitionsettings' type='SETTINGS' settingstype='definition' />
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.uSettingsType:str                  = ''
        self.oXMLNode:Union[Element,None]       = None
        self.aSettingObjects:Dict[str,Settings] = {}
        self.oReAssignObject                    = None

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        self.uSettingsType  = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='settingstype', bMandatory=False,vDefault='interface')
        self.oXMLNode       = oXMLNode
        bRet=super(cWidgetSettings, self).InitWidgetFromXml(oXMLNode=oXMLNode,oParentScreenPage=oParentScreenPage, uAnchor=uAnchor)
        if bRet:
            bRet = self.ParseXMLBaseNode(oXMLNode,oParentScreenPage , uAnchor)
        return bRet

    def Create(self, oParent: Widget) -> bool:

        self.oParent = oParent
        if self.uSettingsType == 'orca':
            return self.CreateReal(oParent)
        else:
            Clock.schedule_once(partial(self.CreateReal,oParent),0)
            return True

    # noinspection PyUnusedLocal
    def CreateReal(self,oParent:Widget,*largs) -> bool:
        uSettingsJSON:str = ''
        uConfigName:str
        oInterFace:cBaseInterFace
        oScript:cBaseScript
        uNewMenuName:str = ReplaceVars('$lvar(579)')
        uOldMenuName:str = 'Kivy'

        try:
            if self.uSettingsType=='powerstati':
                if self.CreateBase(Parent=oParent, Class=SettingsWithSidebar):
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    self.oParent.add_widget(self.oObject)
                    uSettingsJSON = BuildSettingsStringPowerStatus()
                    self.oObject.add_json_panel(ReplaceVars('$lvar(547)'),Globals.oDefinitionConfigParser, data=uSettingsJSON)
                    self.oObject.bind(on_close=self.On_SettingsClose,on_config_change=self.On_PowerStatus_ConfigChange)
                    return True
                return False

            if self.uSettingsType=='interface':
                if self.CreateBase(Parent=oParent, Class=SettingsWithSidebar):
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    self.oParent.add_widget(self.oObject)
                    oInterFace=Globals.oInterFaces.GetInterface(Globals.oTheScreen.uInterFaceToConfig)
                    if oInterFace:
                        oInterFace.oObjectConfig.ConfigureKivySettings(oKivySetting=self.oObject,uConfig=Globals.oTheScreen.uConfigToConfig)
                        self.oObject.bind(on_close=self.On_SettingsClose)
                    return True
                return False

            if self.uSettingsType=='script':
                if self.CreateBase(Parent=oParent, Class=SettingsWithSpinner):
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    self.oParent.add_widget(self.oObject)
                    Globals.oScripts.LoadScript(Globals.oTheScreen.uScriptToConfig)
                    oScript=Globals.oScripts.GetScript(Globals.oTheScreen.uScriptToConfig)
                    if oScript:
                        oScript.oObjectConfig.ConfigureKivySettings(oKivySetting=self.oObject)
                        self.oObject.bind(on_close=self.On_SettingsClose)
                    return True
                return False

            if self.uSettingsType=='interface_discover':
                if self.CreateBase(Parent=oParent, Class=SettingsWithSidebar):
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    self.oParent.add_widget(self.oObject)
                    oInterFace=Globals.oInterFaces.GetInterface(Globals.oTheScreen.uInterFaceToConfig)
                    uConfigName=Globals.oTheScreen.uConfigToConfig
                    if oInterFace:
                        oInterFace.oObjectConfigDiscover.ConfigureKivySettingsForDiscoverParameter(oKivySetting=self.oObject, uConfigName=uConfigName)
                        self.oObject.bind(on_close=self.On_SettingsDiscoverClose)
                    return True
                return False

            if self.uSettingsType=='download':
                if self.CreateBase(Parent=oParent, Class=SettingsWithSidebar):
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    self.oParent.add_widget(self.oObject)
                    Globals.oDownLoadSettings.ConfigDownLoadSettings(oSetting=self.oObject)
                    return True
                return False

            if self.uSettingsType=='orca':
                if self.CreateBase(Parent=oParent, Class=''):
                    self.oObject = Globals.oApp.create_settings()
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    # Replace the old "Kivy" Menu text by "System"
                    oMenu = self.oObject.interface.menu
                    for oChildren in oMenu.children:
                        if isinstance(oChildren,Spinner):
                            for n, uValue in enumerate(oChildren.values):
                                if uValue == uOldMenuName:
                                    oChildren.values[n] = uNewMenuName
                                    oMenu.panel_names[uNewMenuName] = oMenu.panel_names.pop(uOldMenuName)

                    Globals.oApp._app_settings = self.oObject
                    self.oObject.oOrcaWidget =   self
                    self.oObject.size=oParent.size
                    self.oParent.add_widget(self.oObject)
                    Globals.oWinOrcaSettings=oParent
                    self.oObject.bind(on_close=self.On_SettingsClose)
                    self.oObject.bind(on_config_change=self.On_Orca_ConfigChange)
                    return True
                return False

            if self.uSettingsType=='definition':
                if Globals.uDefinitionToConfigure=='':
                    return False

                if self.CreateBase(Parent=oParent, Class=SettingsWithSidebar):
                    self.oObject.interface.content.bar_width='10dp'
                    self.oObject.interface.content.scroll_type=['bars', 'content']
                    settings=self.oObject
                    RegisterSettingTypes(settings)
                    self.oParent.add_widget(self.oObject)
                    uDefinitionName=Globals.uDefinitionToConfigure
                    oDef=Globals.oDefinitions[uDefinitionName]
                    uSettingsJSON = f'[{{ "type": "title","title": "{oDef.uDefPublicTitle}" }},{{"type": "info","title": "$lvar(587)","section": "ORCA","info":"$var(VERSION)"}}]'
                    for uVisSection in oDef.dDefinitionSettingsJSON:
                        uSettingsJSON=oDef.dDefinitionSettingsJSON[uVisSection]
                        uSettingsJSON=ReplaceVars(uSettingsJSON)
                        settings.add_json_panel(ReplaceVars(uVisSection),Globals.oDefinitionConfigParser, data=uSettingsJSON)
                    settings.bind(on_config_change=self.On_Definition_ConfigChange,on_close=self.On_SettingsClose)
                    self.aSettingObjects[uDefinitionName]=self.oObject
                    return True
                return False
        except Exception as e:
            LogError(uMsg=f'Fatal Error creating settings Panel [{self.uSettingsType}]', oException=e)
            Logger.error(uSettingsJSON)
        return False

    def UpdateWidget(self) -> None:

        if self.oObject is None:
            return

        if self.oParent is not None:
            if self.uSettingsType== 'definition':
                uDefinitionName = Globals.uDefinitionToConfigure
                oObject = self.aSettingObjects.get(uDefinitionName)
                if oObject is not None:
                    self.oParent.remove_widget(self.oObject)
                    self.oReAssignObject=oObject
                    Clock.schedule_once(self.Scheduled_AssignExistingObject,0)
                    return

            if (self.uSettingsType=='interface') or \
                (self.uSettingsType=='script') or \
                (self.uSettingsType=='download') or \
                (self.uSettingsType=='definition') or \
                (self.uSettingsType=='powerstati') or \
                (self.uSettingsType=='interface_discover'):
                    self.oParent.remove_widget(self.oObject)
                    self.bIsCreated = False
                    Clock.schedule_once(self.Schedule_AssignNewObject,0)
                    return

            if self.uSettingsType=='orca':
                self.oParent.remove_widget(self.oObject)
                self.bIsCreated = False
                Clock.schedule_once(self.Schedule_AssignNewObject,0)
                return

        self.Create(self.oParent)

    # noinspection PyUnusedLocal
    def On_SettingsClose(self,instance:Settings) -> bool:
        """ Called, when the setting will be closed """
        Globals.oNotifications.SendNotification(uNotification='closesetting_'+self.uSettingsType)
        return True

    # noinspection PyUnusedLocal
    def On_SettingsDiscoverClose(self,instance:Settings) -> bool:
        """ Called, when the discover settings will be closed """
        Globals.oNotifications.SendNotification(uNotification='closesetting_'+self.uSettingsType)
        return True

    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def On_Definition_ConfigChange(self, settings:Settings,config:ConfigParser, section:str, key:str, value:str) -> None:
        """ Called, when a setting has been changed, will set the associated var as well """
        if key in Globals.oDefinitions.aDefinitionSettingVars:
            if value.startswith('button_'):
                SetVar(uVarName = key, oVarValue = str(random()))
            else:
                SetVar(uVarName=key, oVarValue=value)

    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def On_Orca_ConfigChange(self, settings:Settings,config:ConfigParser, section:str, key:str, value:str) -> None:
        """ Called, when a setting has been changed, will set the associated var as well """
        if value.startswith('button_'):
            SetVar(uVarName = key, oVarValue = str(random()))
        else:
            SetVar(uVarName=key, oVarValue=value)
        OrcaConfigParser_On_Setting_Change(config=config,section=section,key=key,value=value)


    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def On_PowerStatus_ConfigChange(self, settings:Settings,config:ConfigParser, section:str, key:str, value:str) -> None:
        """ Called, when a powerstatus var has been changed, will invert the associated var as well """
        if key.startswith('powerstatus_'):
            Var_Invert(key[12:].upper())

    # noinspection PyUnusedLocal
    def Scheduled_AssignExistingObject(self,*largs) -> None:
        self.oObject = self.oReAssignObject
        self.oParent.add_widget(self.oObject)

    # noinspection PyUnusedLocal
    def Schedule_AssignNewObject(self,*largs) -> None:
        self.CreateReal(self.oParent)
