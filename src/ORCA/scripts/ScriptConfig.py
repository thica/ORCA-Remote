# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING
from typing                             import Union
from typing                             import List
if TYPE_CHECKING:
    from ORCA.scripts.BaseScript import cBaseScript

from ORCA.settings.BaseConfig import cBaseConfig

class cScriptConfig(cBaseConfig):
    """
    Class to manage the initialisation/configuration and access the the settings of an Script settings objects
    """

    def __init__(self, oScript:cBaseScript):

        super(cScriptConfig,self).__init__(oScript)

        self.uType                          = 'script'
        self.uWidgetName                    = 'Scriptsettings'
        self.uDefaultConfigName             = 'SCRIPTDEFAULT'

        self.aDiscoverScriptList:Union[List[str],None]  = None
        self.dDefaultSettings               = {'SettingTitle':               {'active': 'enabled',  'order': 0,    'type': 'title' ,       'title': '$lvar(560)'},
                                               'TimeOut':                    {'active': 'disabled', 'order': 1,    'type': 'numericfloat', 'title': '$lvar(6019)', 'desc': '$lvar(6020)', 'section': '$var(ObjectConfigSection)', 'key': 'TimeOut', 'default': '1.0'},
                                               'Host':                       {'active': 'disabled', 'order': 5,    'type': 'string',       'title': '$lvar(6004)', 'desc': '$lvar(6005)', 'section': '$var(ObjectConfigSection)', 'key': 'Host', 'default': '192.168.1.2'},
                                               'Port':                       {'active': 'disabled', 'order': 6,    'type': 'string',       'title': '$lvar(6002)', 'desc': '$lvar(6003)', 'section': '$var(ObjectConfigSection)', 'key': 'Port', 'default': '80'},
                                               'User':                       {'active': 'disabled', 'order': 7,    'type': 'string',       'title': '$lvar(6006)', 'desc': '$lvar(6007)', 'section': '$var(ObjectConfigSection)', 'key': 'User', 'default': ''},
                                               'Password':                   {'active': 'disabled', 'order': 8,    'type': 'string',       'title': '$lvar(6008)', 'desc': '$lvar(6009)', 'section': '$var(ObjectConfigSection)', 'key': 'Password', 'default': ''},
                                               'ConfigChangeButtons':        {'active': 'disabled', 'order': 999,  'type': 'buttons',      'title': '$lvar(565)',  'desc': '$lvar(566)',  'section': '$var(ObjectConfigSection)', 'key': 'configchangebuttons',         'buttons': [{'title': '$lvar(569)', 'id': 'button_add'}, {'title': '$lvar(570)', 'id': 'button_delete'}, {'title': '$lvar(571)', 'id': 'button_rename'}]},
                                               }




