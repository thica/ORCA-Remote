# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import os
from kivy.logger             import Logger
from ORCA.utils.LogError     import LogError

def Ping(uHostname:str, iWaitMS=500) -> bool:
    """ executes an ping statement (Windows Version) """

    try:
        #response = os.system(u"ping -c 1 -w 1 " + uHostname)
        uCmd:str = f'ping -w {iWaitMS} -c 1 ' + uHostname
        Logger.debug('Ping: Sending Command :'+uCmd)
        response = os.system(uCmd)
        Logger.debug('Ping returned :'+str(response))
    except Exception as e:
        LogError(uMsg='Ping: Error on Ping:',oException=e)
        return True

    if response == 0:
        Logger.debug('Ping successful')
    else:
        Logger.debug('Ping failed')

    return response == 0
