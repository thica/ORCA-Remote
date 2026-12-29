# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.settings                  import SettingString

__all__ = ['SettingInputHelper']

class SettingInputHelper(SettingString):
    """ Shows in input field for settings """

    # noinspection PyMissingConstructor,PyUnusedLocal
    def __init__(self, **kwargs):
        self.settings = None
        self.action   = ''
        self.title    = ''
        self.config   = None

    def GetInput(self, settings,config,section,key,title,action,value) -> None:
        """ gets the input """
        # title = title to show
        self.title      = title
        # value = text to change
        self.value      = value
        # key = the key returned on on_config_change
        self.key        = key
        # section = the section returned on on_config_change
        self.section    = section
        # action =      customer vlaue combined to the value
        self.action     = action

        self.settings = settings
        self.config   = config
        self._create_popup(None)

    def _validate(self, instance) -> None:
        """ input is done """
        self._dismiss()
        value = self.textinput.text.strip()
        value='%s:%s:%s'%(self.action, self.value,value)

        self.settings.dispatch('on_config_change', self.config, self.section, self.key, value)

