# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from kivy import Logger

try:
    import netifaces
except Exception as ex:
    Logger.error('Can\'t load netifaces:'+str(ex))

__all__ = ['GetGatewayV6']

def GetGatewayV6() -> str:

    uIP:str        = 'FE80::1'
    uFamily:str    = 'AF_INET6'
    iInet_num:int

    try:
        iInet_num = getattr(netifaces, uFamily)
        dGateways:Dict = netifaces.gateways()
        # noinspection PyTypeChecker
        uIP  = dGateways['default'][iInet_num][0]
    except Exception:
        # Logger.error('Error on GetGatewayV6:'+str(e))
        pass

    return uIP