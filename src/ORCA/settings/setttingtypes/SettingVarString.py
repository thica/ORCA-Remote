# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.settings                  import SettingString
from ORCA.Globals import Globals


__all__ = ['SettingVarString']

class SettingVarString(SettingString):
    def set_value(self, section, key, value):
        value:str=value.replace(str(Globals.iVersion),'$var(REPVERSION)')
        return super().set_value(section, key, value)

