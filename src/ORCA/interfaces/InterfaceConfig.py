# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                                 import annotations
from typing                                     import TYPE_CHECKING

from typing import                              List
from typing import                              Dict
from typing import                              Union

from kivy.config                                import ConfigParser as KivyConfigParser
from ORCA.settings.BaseConfig                   import cBaseConfig
from ORCA.Globals                               import Globals

if TYPE_CHECKING:
    from ORCA.interfaces.BaseInterface import cBaseInterFace
    from ORCA.interfaces.BaseInterfaceSettings import cBaseInterFaceSettings
    from ORCA.scripts.BaseScript import cBaseScript


class cInterFaceConfig(cBaseConfig):
    """ Class to manage the initialisation/configuration and access toe the settings of an Interface settings objects
g
    """

    def __init__(self, oInterFace:cBaseInterFace):

        super(cInterFaceConfig,self).__init__(oInterFace)

        self.uType                          = 'interface'
        self.uWidgetName                    = 'Interfacesettings'
        self.uDefaultConfigName             = 'DEVICE_DEFAULT'
        self.dDefaultSettings               = {'SettingTitle':               {'active': 'enabled',  'order': 0,   'type': 'title' ,         'title': '$lvar(560)'},
                                               'Host':                       {'active': 'disabled', 'order': 1,   'type': 'string',         'title': '$lvar(6004)', 'desc': '$lvar(6005)', 'section': '$var(ObjectConfigSection)', 'key': 'Host',                        'default': '192.168.1.2'},
                                               'Port':                       {'active': 'disabled', 'order': 2,   'type': 'string',         'title': '$lvar(6002)', 'desc': '$lvar(6003)', 'section': '$var(ObjectConfigSection)', 'key': 'Port',                        'default': '80'},
                                               'MAC':                        {'active': 'disabled', 'order': 3,   'type': 'string',         'title': "$lvar(619)",  'desc': "$lvar(6043)", 'section': '$var(ObjectConfigSection)', 'key': 'MAC',                         'default': 'aa:bb:cc:dd:ee:ff'},
                                               'User':                       {'active': 'disabled', 'order': 4,   'type': 'string',         'title': '$lvar(6006)', 'desc': '$lvar(6007)', 'section': '$var(ObjectConfigSection)', 'key': 'User',                        'default': 'root'},
                                               'Password':                   {'active': 'disabled', 'order': 5,   'type': 'string',         'title': '$lvar(6008)', 'desc': '$lvar(6009)', 'section': '$var(ObjectConfigSection)', 'key': 'Password',                    'default': ''},
                                               'FNCodeset':                  {'active': 'disabled', 'order': 6,   'type': 'scrolloptions',  'title': '$lvar(6000)', 'desc': '$lvar(6001)', 'section': '$var(ObjectConfigSection)', 'key': 'FNCodeset',                   'default': 'Select',  'options': ['$var(InterfaceCodesetList)']},
                                               'ParseResult':                {'active': 'disabled', 'order': 7,   'type': 'scrolloptions',  'title': '$lvar(6027)', 'desc': '$lvar(6028)', 'section': '$var(ObjectConfigSection)', 'key': 'ParseResult',                 'default': 'store',    'options': ['no','tokenize','store','json','dict','xml']},
                                               'TokenizeString':             {'active': 'disabled', 'order': 8,   'type': 'string',         'title': '$lvar(6029)', 'desc': '$lvar(6030)', 'section': '$var(ObjectConfigSection)', 'key': 'TokenizeString',              'default': ':'},
                                               'TimeOut':                    {'active': 'disabled', 'order': 9,   'type': 'numericfloat',   'title': '$lvar(6019)', 'desc': '$lvar(6020)', 'section': '$var(ObjectConfigSection)', 'key': 'TimeOut',                     'default': '1.0'},
                                               'TimeOutReceive':             {'active': 'disabled', 'order': 10,  'type': 'numericfloat',   'title': '$lvar(6044)', 'desc': '$lvar(6045)', 'section': '$var(ObjectConfigSection)', 'key': 'TimeOutReceive',              'default': '1.0'},
                                               'TimeToClose':                {'active': 'disabled', 'order': 11,  'type': 'numeric',        'title': '$lvar(6010)', 'desc': '$lvar(6011)', 'section': '$var(ObjectConfigSection)', 'key': 'TimeToClose',                 'default': '10'},
                                               'RetryCount':                 {'active': 'disabled', 'order': 12,  'type': 'numeric',        'title': '$lvar(6041)', 'desc': '$lvar(6042)', 'section': '$var(ObjectConfigSection)', 'key': 'RetryCount',                  'default': '2'},
                                               'NeedsPause':                 {'active': 'enabled',  'order': 13,  'type': 'bool',           'title': '$lvar(813)',  'desc': '$lvar(814)',  'section': '$var(ObjectConfigSection)', 'key': 'NeedsPause',                  'default': '0'},
                                               'NeedsResume':                {'active': 'enabled',  'order': 14,  'type': 'bool',           'title': '$lvar(815)',  'desc': '$lvar(816)',  'section': '$var(ObjectConfigSection)', 'key': 'NeedsResume',                 'default': '0'},
                                               'NeedsRestore':               {'active': 'enabled',  'order': 15,  'type': 'bool',           'title': '$lvar(817)',  'desc': '$lvar(818)',  'section': '$var(ObjectConfigSection)', 'key': 'NeedsRestore',                'default': '0'},
                                               'NeedsDeInit':                {'active': 'enabled',  'order': 16,  'type': 'bool',           'title': '$lvar(821)',  'desc': '$lvar(822)',  'section': '$var(ObjectConfigSection)', 'key': 'NeedsDeInit',                 'default': '0'},
                                               'DisableInterFaceOnError':    {'active': 'disabled', 'order': 17,  'type': 'bool',           'title': '$lvar(529)',  'desc': '$lvar(530)',  'section': '$var(ObjectConfigSection)', 'key': 'DisableInterFaceOnError',     'default': '0'},
                                               'DiscoverSettingButton':      {'active': 'disabled', 'order': 18,  'type': 'buttons',        'title': '$lvar(6033)', 'desc': '$lvar(6034)', 'section': '$var(ObjectConfigSection)', 'key': 'DiscoverSettings',            'buttons': [{'title': 'Discover Settings', 'id': 'button_discover'}]},
                                               'ConfigChangeButtons':        {'active': 'enabled',  'order': 999, 'type': 'buttons',        'title': '$lvar(565)',  'desc': '$lvar(566)',  'section': '$var(ObjectConfigSection)', 'key': 'configchangebuttons',         'buttons': [{'title': '$lvar(569)', 'id': 'button_add'}, {'title': '$lvar(570)', 'id': 'button_delete'}, {'title': '$lvar(571)', 'id': 'button_rename'}]}
                                              }



        self.aDiscoverScriptList:Union[List[str],None]        = None
        self.dGenericDiscoverSettings:Dict[str,Dict]  = \
                                              { 'DiscoverScriptName':          {'active': 'hidden',   'order': 100,  'scriptsection': '$lvar(539)', 'type': 'scrolloptions',  'title': '$lvar(6035)', 'desc': '$lvar(6036)', 'section': '$var(ObjectConfigSection)', 'key': 'DiscoverScriptName',          'default': '', 'options':['$var(DISCOVERSCRIPTLIST)']},
                                                'SaveDiscoveredIP':            {'active': 'hidden',   'order': 101,  'scriptsection': '$lvar(539)', 'type': 'bool',           'title': '$lvar(6031)', 'desc': '$lvar(6032)', 'section': '$var(ObjectConfigSection)', 'key': 'SaveDiscoveredIP',            'default': '1'},
                                                'OldDiscoveredIP':             {'active': 'hidden',   'order': 102,  'scriptsection': '$lvar(539)', 'type': 'string',         'title': '$lvar(6021)', 'desc': '$lvar(6022)', 'section': '$var(ObjectConfigSection)', 'key': 'OldDiscoveredIP',             'default': ''},
                                                'CheckDiscoverButton':         {'active': 'disabled', 'order': 103,  'scriptsection': '$lvar(539)', 'type': 'buttons',        'title': 'Check Discover', 'desc': '$lvar(6034)', 'section': '$var(ObjectConfigSection)', 'key': 'CheckDiscover', 'buttons': [{'title': 'Check Discover', 'id': 'button_checkdiscover'}]},
                                              }


    def On_ConfigChange(self, oSettings:cBaseInterFaceSettings, oConfig:KivyConfigParser, uSection:str, uKey:str, uValue:str) -> None:
        """
        reacts, if user changes a setting

        :param setting oSettings: The kivy settings object
        :param KivyConfigParser oConfig: The Kivy config parser
        :param string uSection: The section of the change
        :param string uKey: The key name
        :param string uValue: The value
        """

        super().On_ConfigChange(oSettings, oConfig, uSection, uKey, uValue)

        if uKey == 'DiscoverSettings':
            Globals.oTheScreen.uConfigToConfig = uSection
            Globals.oTheScreen.AddActionShowPageToQueue(uPageName='Page_InterfaceSettingsDiscover')
        elif uKey == 'FNCodeset':
            oSetting = self.oObject.GetSettingObjectForConfigName(uConfigName=uSection)
            oSetting.aIniSettings[uKey] = uValue
            oSetting.ReadCodeset()

    def GetSettingParFromVar(self, uLink:str) -> str:
        """
        Returns a setting var of a an other interface or config
        The Interface must already be initialized
        syntax should be: linked:interfacename:configname:varname

        :rtype: str
        :param str uLink: The link: syntax should be: linked:interfacename:configname:varname
        :return: The Value of the linked setting, empty string, if not found
        """

        aLinks:List[str,str,str,str] = uLink.split(':')
        if len(aLinks) == 4:
            uInterFaceName  = aLinks[1]
            uConfigName     = aLinks[2]
            uSettingParName = aLinks[3]
            Globals.oInterFaces.LoadInterface(uInterFaceName)
            oInterface:cBaseInterFace        = Globals.oInterFaces.GetInterface(uInterFaceName)
            oSetting:cBaseInterFaceSettings  = oInterface.GetSettingObjectForConfigName(uConfigName=uConfigName)
            oSetting.Discover()
            return self.GetSettingParFromVar2(uObjectName=uInterFaceName, uConfigName=uConfigName, uSettingParName=uSettingParName)
        return ""

    def CreateSettingJsonCombined(self, **kwargs) -> Dict[str,Dict]:
        """
        Creates a json dict which holds all the setting definitions of
        the core interface plus the settings from the discover script (if requested)

        :keyword name: oSetting: an IterFaceSettings Object, needs to be cBaseInterFaceSettings
        :keyword name: bIncludeDiscoverSettings: If we want to include the discover settings, needs to be bools
        :return: a dict of combined settings
        """

        oSetting:cBaseInterFaceSettings    = kwargs.get('oSetting')
        bIncludeDiscoverSettings:bool      = kwargs.get('bIncludeDiscoverSettings',True)
        dRet:Dict[str,Dict]                = super().CreateSettingJsonCombined(**kwargs)
        iOrder:int
        iMax:int
        iLastOrder: int

        if 'DiscoverSettingButton' in dRet and bIncludeDiscoverSettings:
            dRet.update(self.dGenericDiscoverSettings)
            if self.aDiscoverScriptList is None:
                self.aDiscoverScriptList = Globals.oScripts.GetScriptListForScriptType('DEVICE_DISCOVER')
            iLastOrder = 200
            for uDiscoverScriptName in self.aDiscoverScriptList:
                oScript:cBaseScript = Globals.oScripts.LoadScript(uDiscoverScriptName)
                dScriptJSONSettings:Dict[str,Dict] = oScript.GetClass('cScript').GetConfigJSONforParameters(oSetting.aIniSettings)
                iMax = 0
                for uKey in dScriptJSONSettings:
                    uTempKey:str                     = uDiscoverScriptName + '_' + uKey
                    dRet[uTempKey]                   = dScriptJSONSettings[uKey]
                    dRet[uTempKey]['key']            = uDiscoverScriptName.upper() + '_' + dScriptJSONSettings[uKey]['key']
                    dRet[uTempKey]['scriptsection']  = uDiscoverScriptName
                    dRet[uTempKey]['active']         = 'hidden'
                    iOrder                           = dRet[uTempKey]['order']
                    iMax                             = max(iMax,iOrder)
                    dRet[uTempKey]['order']          = iOrder+iLastOrder

                iLastOrder+=iMax
        self.dSettingsCombined = dRet
        return dRet

