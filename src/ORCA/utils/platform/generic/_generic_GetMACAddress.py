# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Dict

import uuid
import re

from kivy import Logger

try:
    import netifaces
except Exception as ex:
    Logger.error('Can\'t load netifaces:'+str(ex))

from ORCA.Globals import Globals

__all__ = ['GetMACAddress']

def GetMACAddress() -> List:

    uInet_Type:str        = 'AF_INET'
    iInet_num:int

    uRetColon:str = '00:00:00:00:00:00'
    uRetDash:str  = '00-00-00-00-00-00'

    try:
        iInet_num = getattr(netifaces, uInet_Type)
        aInterfaces:List = netifaces.interfaces()
        for uNetiface in aInterfaces:
            dNetInfo:Dict = netifaces.ifaddresses(uNetiface)
            aNetDetails:List = dNetInfo.get(iInet_num)
            if aNetDetails is not None and len(aNetDetails)>0:
                dNetDetails:Dict = aNetDetails[0]
                if dNetDetails['addr'] == Globals.uIPAddressV4:
                    uRetColon = netifaces.ifaddresses(uNetiface)[netifaces.AF_LINK][0]['addr']
                    uRetDash  = uRetColon.replace(':','-')
                    return [uRetColon,uRetDash]
    except Exception:
        pass

    try:
        uRetColon = ':'.join(re.findall('..', '%012x' % uuid.getnode()))
        uRetDash  = '-'.join(re.findall('..', '%012x' % uuid.getnode()))
    except Exception as e:
        Logger.error('Error on GetMACAdress:'+str(e))
    return [uRetColon,uRetDash]
