# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.settings                  import SettingString
from kivy.uix.settings                  import SettingItem
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs

__all__ = ['SettingInfo']

class SettingInfo(SettingString):
    """ A setting item, which just shows an information """
    def __init__(self, **kwargs):
        self.register_event_type('on_release')
        super(SettingItem, self).__init__(**RemoveNoClassArgs(dInArgs=kwargs,oObject=SettingString))
        uValue:str = kwargs['info']
        self.value = uValue
    def _create_popup(self, instance) -> None:
        """ shows the popup """
        SettingString._create_popup(self,instance)
        self.textinput.readonly=True
        #self.textinput._copy(self.value)

    def set_value(self, section, key, value):
        """ set_value normally reads the configparser values and runs on an error
        to do nothing here """
        return

