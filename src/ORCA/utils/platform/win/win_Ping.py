# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import os
from kivy.logger             import Logger
from ORCA.utils.LogError     import LogError

def Ping(uHostname:str, iWaitMS=500) -> bool:
    """ executes an ping statement (Windows Version)
        This needs to different to other OS, as
        Microsoft Ping returns a successful ping
        even if the host is down
    """
    try:
        uCmd:str = f'ping -n 1 -w {iWaitMS} {uHostname}'
        Logger.debug('Ping: Sending Command :'+uCmd)

        oStream = os.popen(uCmd)
        oStream._stream.reconfigure(encoding='latin', newline="")
        uResponse = oStream.read()

        Logger.debug(f'Ping returned {uResponse}')
        if "TTL=" in uResponse:
            Logger.debug('Ping successful')
            return True
        else:
            Logger.debug('Ping failed')
            return False

    except Exception as e:
        LogError(uMsg='Ping: Error on Ping, setting to True:',oException=e)
        return True


    return response == 0
