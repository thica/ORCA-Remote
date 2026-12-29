# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import ipaddress
import socket
from typing                                         import Dict
from typing                                         import List

from ifaddr                                         import get_adapters
# noinspection PyUnresolvedReferences
from jnius                                          import autoclass
# noinspection PyUnresolvedReferences
from jnius                                          import cast
# noinspection PyUnresolvedReferences
from android                                        import mActivity
from kivy.logger                                    import Logger

from ORCA.utils.NetworkInterfaceDetails             import cNetworkInterfaceDetails
from ORCA.utils.LogError                            import LogError
from ORCA.utils.typeconvert                         import ToUnicode

__all__ = ['GetNetworkInterfaceDetails', 'GetActiveNetworkInfo']

# Keys of the info dictionaries, empty string = unknown
aInfoKeys:List[str] = ['ip4', 'mask4', 'gateway4', 'broadcast4', 'ip6', 'mask6', 'gateway6', 'interface', 'mac']


def _EmptyInfo() -> Dict[str, str]:
    return {uKey: '' for uKey in aInfoKeys}


def GetActiveNetworkInfo() -> Dict[str, str]:
    """
    Returns the details of the active network as dictionary (keys: see aInfoKeys, empty string = unknown)
    Also used by android_GetIPAddressV4, so IP address, netmask and gateway always belong to the same network
    """
    # Preferred: the active network via ConnectivityManager (real netmask, gateway and IPv6, works for wifi and ethernet)
    dInfo:Dict[str, str] = _GetConnectivityInfo()

    # Fallback: the (deprecated) WifiManager API, fills only the missing values
    # The IPv4 values are only taken as a whole, so they always belong to the same network
    dWifi:Dict[str, str] = _GetWifiInfo()
    if not dInfo['ip4'] and dWifi['ip4']:
        for uKey in ('ip4', 'mask4', 'gateway4', 'broadcast4'):
            dInfo[uKey] = dWifi[uKey]
    for uKey in ('ip6', 'mask6', 'gateway6', 'interface', 'mac'):
        if not dInfo[uKey]:
            dInfo[uKey] = dWifi[uKey]

    if dInfo['ip4']:
        # Last resort guesses, if the APIs did not deliver the values
        if not dInfo['gateway4']:
            dInfo['gateway4'] = dInfo['ip4'][:dInfo['ip4'].rfind('.')] + '.1'
            Logger.debug(f'Android network: Gateway unknown, guessing {dInfo["gateway4"]}')
        if not dInfo['mask4']:
            dInfo['mask4'] = '255.255.255.0'
        if not dInfo['broadcast4']:
            dInfo['broadcast4'] = _GetBroadcast(uIP=dInfo['ip4'], uNetMask=dInfo['mask4'])
    else:
        Logger.warning('Android network: No IPv4 address found')

    Logger.debug(f'Android network: {dInfo}')
    return dInfo


def GetNetworkInterfaceDetails() -> List[cNetworkInterfaceDetails]:
    """
    Gets the networking details from an Android device
    :return: A list with the details of the active network interface (wifi, ethernet, ...)
    """

    aRet:List[cNetworkInterfaceDetails] = []

    try:
        dInfo:Dict[str, str] = GetActiveNetworkInfo()
        if not dInfo['ip6']:
            dInfo['ip6'] = GetIPAddressV6()

        oDetails:cNetworkInterfaceDetails = cNetworkInterfaceDetails()
        # Only overwrite the defaults of cNetworkInterfaceDetails with known values
        if dInfo['ip4']:
            oDetails.V4.uIPAddress = dInfo['ip4']
            oDetails.V4.uNetMask   = dInfo['mask4']
            oDetails.V4.uGateWay   = dInfo['gateway4']
            oDetails.V4.uBroadcast = dInfo['broadcast4']
        if dInfo['ip6']:
            oDetails.V6.uIPAddress = dInfo['ip6']
            if dInfo['mask6']:
                oDetails.V6.uNetMask = dInfo['mask6']
            if dInfo['gateway6']:
                oDetails.V6.uGateWay = dInfo['gateway6']
        if dInfo['interface']:
            oDetails.uInternalID = dInfo['interface']
        # Since Android 6 the real MAC address is hidden, the API returns 02:00:00:00:00:00
        if dInfo['mac']:
            oDetails.uMacAddressColon = dInfo['mac']
            oDetails.uMacAddressDash  = dInfo['mac'].replace(':', '-')

        _SetAdapterNames(oDetails=oDetails, uIP=dInfo['ip4'], uInterface=dInfo['interface'])

        oDetails.bDefault = True
        aRet.append(oDetails)

    except Exception as e:
        LogError(uMsg='Cannot get network information (android/generic) #3:', oException=e)

    return aRet


def _GetConnectivityInfo() -> Dict[str, str]:
    """ Reads IP addresses, netmask, gateway and interface name of the active network from the LinkProperties """
    dInfo:Dict[str, str] = _EmptyInfo()
    try:
        Context = autoclass('android.content.Context')
        oConnectivityManager = cast('android.net.ConnectivityManager', mActivity.getSystemService(Context.CONNECTIVITY_SERVICE))
        oNetwork = oConnectivityManager.getActiveNetwork()
        if oNetwork is None:
            Logger.warning('Android network: No active network')
            return dInfo
        oLinkProperties = oConnectivityManager.getLinkProperties(oNetwork)
        if oLinkProperties is None:
            return dInfo

        dInfo['interface'] = ToUnicode(oLinkProperties.getInterfaceName() or '')

        # IP addresses with prefix length
        aLinkAddresses = oLinkProperties.getLinkAddresses()
        for i in range(aLinkAddresses.size()):
            oLinkAddress = aLinkAddresses.get(i)
            uAddress:str = oLinkAddress.getAddress().getHostAddress()
            iPrefix:int  = oLinkAddress.getPrefixLength()
            if ':' in uAddress:
                uAddress = uAddress.split('%')[0]
                # ignore link local addresses (fe80::)
                if not dInfo['ip6'] and not uAddress.lower().startswith('fe80'):
                    dInfo['ip6']   = uAddress
                    dInfo['mask6'] = f'{ipaddress.IPv6Network(f"::/{iPrefix}").netmask}/{iPrefix}'
            elif not dInfo['ip4']:
                oNet = ipaddress.IPv4Network(f'{uAddress}/{iPrefix}', strict=False)
                dInfo['ip4']        = uAddress
                dInfo['mask4']      = str(oNet.netmask)
                dInfo['broadcast4'] = str(oNet.broadcast_address)

        # Default gateways (IPv4 and IPv6)
        aRoutes = oLinkProperties.getRoutes()
        for i in range(aRoutes.size()):
            oRoute   = aRoutes.get(i)
            oGateway = oRoute.getGateway()
            if not oRoute.isDefaultRoute() or oGateway is None:
                continue
            uGateway:str = oGateway.getHostAddress().split('%')[0]
            if ':' in uGateway:
                # usually a link local address (fe80::), which is correct for IPv6
                if not dInfo['gateway6'] and uGateway != '::':
                    dInfo['gateway6'] = uGateway
            elif not dInfo['gateway4'] and uGateway != '0.0.0.0':
                dInfo['gateway4'] = uGateway

    except Exception as e:
        LogError(uMsg='Cannot get network information (android/connectivity) #1:', oException=e)
    return dInfo


def _GetWifiInfo() -> Dict[str, str]:
    """ Fallback: reads IP address, netmask, gateway and MAC from the (deprecated) WifiManager """
    dInfo:Dict[str, str] = _EmptyInfo()
    try:
        Context = autoclass('android.content.Context')
        oWifiManager = cast('android.net.wifi.WifiManager', mActivity.getSystemService(Context.WIFI_SERVICE))
        oWifiInfo = oWifiManager.getConnectionInfo()
        if oWifiInfo is not None:
            iIP:int = oWifiInfo.getIpAddress()
            if iIP:
                dInfo['ip4'] = IntToIP(iIP)
            dInfo['mac'] = oWifiInfo.getMacAddress() or ''

        # DhcpInfo belongs to the WifiManager, not to the WifiInfo
        oDhcpInfo = oWifiManager.getDhcpInfo()
        if oDhcpInfo is not None:
            if oDhcpInfo.netmask:
                dInfo['mask4'] = IntToIP(oDhcpInfo.netmask)
            if oDhcpInfo.gateway:
                dInfo['gateway4'] = IntToIP(oDhcpInfo.gateway)
    except Exception as e:
        LogError(uMsg='Cannot get network information (android/wifi) #2:', oException=e)
    return dInfo


def _SetAdapterNames(*, oDetails:cNetworkInterfaceDetails, uIP:str, uInterface:str) -> None:
    """ Gets the adapter names via ifaddr, matched by the IPv4 address (or the interface name) """
    try:
        for oAdapter in get_adapters():
            bMatch:bool   = bool(uInterface) and ToUnicode(oAdapter.name) == uInterface
            uNiceName:str = oAdapter.nice_name
            for oIP in oAdapter.ips:
                if uIP and oIP.ip == uIP:
                    bMatch    = True
                    uNiceName = oIP.nice_name
                    break
            if bMatch:
                oDetails.uAdapterName        = ToUnicode(oAdapter.name)
                oDetails.uPysicalAdapterName = oAdapter.nice_name
                oDetails.uInternalID         = ToUnicode(oAdapter.name)
                oDetails.uAdapterNiceName    = uNiceName
                return
        if uInterface:
            oDetails.uAdapterName = uInterface
        Logger.debug(f'Android network: No adapter found for {uIP} / {uInterface}')
    except Exception as e:
        LogError(uMsg='Cannot get network information (android/ifaddr) #4:', oException=e)


def _GetBroadcast(*, uIP:str, uNetMask:str) -> str:
    """ Calculates the broadcast address, assumes a /24 network if the netmask is unknown """
    try:
        return str(ipaddress.IPv4Network(f'{uIP}/{uNetMask or "255.255.255.0"}', strict=False).broadcast_address)
    except Exception:
        return uIP[:uIP.rfind('.')] + '.255'


def IntToIP(iIP:int) -> str:
    """ Converts an IPv4 address in Android byte order (little endian int) into a string """
    return f'{(iIP & 0xff):d}.{(iIP >> 8 & 0xff):d}.{(iIP >> 16 & 0xff):d}.{(iIP >> 24 & 0xff):d}'


def GetIPAddressV6() -> str:
    """ Fallback: finds the local IPv6 address used for outgoing connections (no data is sent) """
    uIP:str = ''
    try:
        with socket.socket(socket.AF_INET6, socket.SOCK_DGRAM) as oSocket:
            # Fails, if there is no IPv6 route, which is not an error
            oSocket.connect(('2001:db8:85a3::8a2e:370:7334', 1))
            uIP = oSocket.getsockname()[0]
        Logger.debug(f'Found IPv6 Address: {uIP}')
    except Exception as e:
        Logger.debug(f'No IPv6 Address found: {e}')
    return uIP