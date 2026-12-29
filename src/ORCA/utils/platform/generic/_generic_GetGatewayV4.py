# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from kivy import Logger
from ORCA.Globals import Globals

try:
    import netifaces
except Exception as ex:
    Logger.error('Can\'t load netifaces:'+str(ex))

__all__ = ['GetGatewayV4']

def GetGatewayV4() -> str:

    uFamily:str    = 'AF_INET'
    iInet_num:int

    try:
        iInet_num = getattr(netifaces, uFamily)
        dGateways:Dict = netifaces.gateways()
        # noinspection PyTypeChecker
        uIP  = dGateways['default'][iInet_num][0]
    except Exception as e:
        Logger.error('Error on GetGatewayV4, using fallback:'+str(e))
        uIP:str = Globals.uIPAddressV4[:Globals.uIPAddressV4.rfind('.')] + '.1'
    return uIP