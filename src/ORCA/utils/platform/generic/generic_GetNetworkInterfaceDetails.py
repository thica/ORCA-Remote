# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                                 import List
from typing                                 import Dict
from ORCA.utils.NetworkInterfaceDetails     import cNetworkInterfaceDetails
from ORCA.utils.platform                    import OS_GetIPAddressV4
from ORCA.utils.platform                    import OS_GetIPAddressV6
from kivy                                   import Logger
from ORCA.utils.LogError                    import LogError

try:
    import ifaddr
except Exception as e:
    Logger.error('Can\'t load ifaddr:'+str(e))

try:
    import netifaces
except Exception as e:
    Logger.error('Can\'t load netifaces:'+str(e))

__all__ = ['GetNetworkInterfaceDetails']

def GetNetworkInterfaceDetails() -> List[cNetworkInterfaceDetails]:
    """
        Gets the networking details from all interfaces on the device
        uses netifaces and ifaddr, both not available on all platforms
        This should work for windows and unix

        :return: A list of interfacedetails for all interfaces
        """

    uInet4_Type:str         = 'AF_INET'
    uInet6_Type: str        = 'AF_INET6'
    uLink_Type:str          = 'AF_LINK'

    iInet4_num:int
    iInet6_num: int
    iLink_num: int

    uDefaultIPv4:str = OS_GetIPAddressV4()
    uDefaultIPv6: str = OS_GetIPAddressV6()

    aRet:List[cNetworkInterfaceDetails] = []

    try:
        iInet4_num = getattr(netifaces, uInet4_Type)
        iInet6_num = getattr(netifaces, uInet6_Type)
        iLink_num = getattr(netifaces, uLink_Type)

        aInterfaces:List = netifaces.interfaces()
        aAdapters:List = ifaddr.get_adapters()
        dGateways: Dict = netifaces.gateways()

        for uNetiface in aInterfaces:
            oNetworkInterfaceDetails = cNetworkInterfaceDetails()
            oNetworkInterfaceDetails.uInternalID=uNetiface
            dNetInfo:Dict = netifaces.ifaddresses(uNetiface)
            # first we look for the Mac Adress (and we just take the first one)
            if dNetInfo.get(iLink_num) is not None:
                if len(dNetInfo[iLink_num])>0:
                    oNetworkInterfaceDetails.uMacAddressColon = dNetInfo[iLink_num][0]['addr']
                    oNetworkInterfaceDetails.uMacAddressDash = oNetworkInterfaceDetails.uMacAddressColon.replace(':', '-')
            # Then look for the IPV4 stuff
            if dNetInfo.get(iInet4_num) is not None:
                if len(dNetInfo[iInet4_num]) > 0:
                    oNetworkInterfaceDetails.V4.uIPAddress  = dNetInfo[iInet4_num][0].get('addr','')
                    oNetworkInterfaceDetails.V4.uNetMask    = dNetInfo[iInet4_num][0].get('netmask','')
                    oNetworkInterfaceDetails.V4.uBroadcast  = dNetInfo[iInet4_num][0].get('broadcast','')
                    try:
                        oNetworkInterfaceDetails.V4.uGateWay =  dGateways['default'][iInet4_num][0]
                    except Exception:
                        pass
            #finally for the V6 staff
            if dNetInfo.get(iInet6_num) is not None:
                if len(dNetInfo[iInet6_num]) > 0:
                    oNetworkInterfaceDetails.V6.uIPAddress = dNetInfo[iInet6_num][0].get('addr','')
                    oNetworkInterfaceDetails.V6.uNetMask = dNetInfo[iInet6_num][0].get('netmask','')
                    oNetworkInterfaceDetails.V6.uBroadcast= dNetInfo[iInet6_num][0].get('broadcast','')
                    try:
                        oNetworkInterfaceDetails.V6.uGateWay = dGateways['default'][iInet6_num][0]
                    except Exception:
                        pass

            for oAdapter in aAdapters:
                if oAdapter.name==oNetworkInterfaceDetails.uInternalID:
                    oNetworkInterfaceDetails.uAdapterName = oAdapter.name
                    oNetworkInterfaceDetails.uAdapterNiceName = oAdapter.nice_name
                    oNetworkInterfaceDetails.uPysicalAdapterName = oAdapter.nice_name
                    break

            if oNetworkInterfaceDetails.V4.uIPAddress !='' or oNetworkInterfaceDetails.V6.uIPAddress!='':
                aRet.append(oNetworkInterfaceDetails)

        for oNetworkInterfaceDetails in aRet:
            if oNetworkInterfaceDetails.V4.uIPAddress==uDefaultIPv4 or oNetworkInterfaceDetails.V6==uDefaultIPv6:
                oNetworkInterfaceDetails.bDefault=True
                break

        return aRet

    except Exception as e:
        LogError(uMsg='Cannot get network information (generic):', oException=e)

    return aRet

