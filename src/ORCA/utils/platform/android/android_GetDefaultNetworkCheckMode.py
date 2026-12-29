# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

def GetDefaultNetworkCheckMode() -> str:
    """ returns the default way for an OS hpw to check if a device is online"""
    # return "ping"
    # temporary disabled until fixed by kivy
    return 'system'
