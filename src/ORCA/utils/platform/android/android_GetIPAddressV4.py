# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                                                import Logger

from ORCA.utils.platform.android.android_GetNetworkInterfaceDetails import GetActiveNetworkInfo
from ORCA.utils.platform.generic.generic_GetIPAddressV4         import GetIPAddressV4 as Generic_GetIPAddressV4

__all__ = ['GetIPAddressV4']


def GetIPAddressV4() -> str:
    """
    Returns the IPv4 address of the active network (wifi, ethernet, ...)
    Uses the same source as the network interface details, so IP address, netmask and gateway always match
    Falls back to the generic detection, if Android does not report an active network
    """
    uIP:str = ''
    try:
        uIP = GetActiveNetworkInfo()['ip4']
    except Exception as e:
        Logger.warning(f'Android GetIPAddressV4: Can\'t get the active network: {e}')

    if not uIP:
        uIP = Generic_GetIPAddressV4()
        Logger.debug(f'Android GetIPAddressV4: Using generic detection: {uIP}')
    else:
        Logger.debug(f'Android GetIPAddressV4: {uIP}')
    return uIP
