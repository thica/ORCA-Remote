# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Dict
from kivy import Logger
from ORCA.Globals import Globals

__all__ = ['GetSubnetV4']

def GetSubnetV4() -> str:

    uPreferredAdapter:str = 'eth0'
    uInet_Type:str        = 'AF_INET'
    uRet:str              = '192.168.1.255'
    uMainIp:str
    aFound:List[Dict]     = []
    bLoaded:bool          = False
    dFound:Dict
    iInet_num:int

    try:
        try:
            import netifaces
            bLoaded = True
            Logger.debug('GetSubnetV4: loaded netifaces')
        except Exception as ex:
            Logger.error('GetSubnetV4: Can\'t load netifaces, using fallback:'+str(ex))

        if bLoaded:
            # noinspection PyUnboundLocalVariable
            iInet_num = getattr(netifaces, uInet_Type)
            aInterfaces:List = netifaces.interfaces()

            for uNetiface in aInterfaces:
                dNetInfo:Dict    = netifaces.ifaddresses(uNetiface)
                aNetDetails:List = dNetInfo.get(iInet_num)
                if aNetDetails is not None and len(aNetDetails)>0:
                    dNetDetails:Dict = aNetDetails[0]
                    aFound.append(dNetDetails)
                    if uNetiface == uPreferredAdapter:
                        aFound = [dNetDetails]
                        break

            if Globals.uIPAddressV4:
                uMainIp = Globals.uIPAddressV4[:Globals.uIPAddressV4.rfind('.')]
            else:
                uMainIp='192'

            # we prefer a local subnet if given
            if len(aFound)>0:
                uRet = aFound[-1]['broadcast']

            for dFound in aFound:
                if dFound['addr'].startswith(uMainIp):
                    uRet=dFound['broadcast']
                    break
        else:
            # Fallback on all platforms, if netifaces doesn't work
            if Globals.uIPAddressV4:
                aIPV4:List=Globals.uIPAddressV4.split('.')
                uRet  = f'{aIPV4[0]}.{aIPV4[1]}.{aIPV4[2]}.255'
            else:
                uRet = '192.168.1.255'
    except Exception as e:
        Logger.error('Error on GetSubnetV4:'+str(e))
        if Globals.uIPAddressV4:
            aIPV4: List = Globals.uIPAddressV4.split('.')
            uRet  = f'{aIPV4[0]}.{aIPV4[1]}.{aIPV4[2]}.255'
        else:
            uRet = '192.168.1.255'

    return uRet