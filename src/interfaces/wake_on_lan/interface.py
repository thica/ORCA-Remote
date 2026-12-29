# -*- coding: utf-8 -*-
# Wake-On-LAN
#
# Parts of Code take from Copyright notice below
#
# Copyright (C) 2002 by Micro Systems Marc Balmer
# Written by Marc Balmer, marc@msys.ch, http://www.msys.ch/
# This code is free software under the GPL

"""
    ORCA Open Remote Control Application
    Copyright (C) 2013-2027  Carsten Thielepape
    Please contact me by : https://www.orca-remote.org

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from typing                                     import Dict
from typing                                     import List
from typing                                     import Optional

import ipaddress
import socket

from kivy.logger                                import Logger
from ORCA.interfaces.BaseInterface              import cBaseInterFace
from ORCA.interfaces.BaseInterfaceSettings      import cBaseInterFaceSettings
from ORCA.action.Action                         import cAction
from ORCA.actions.ReturnCode                    import eReturnCode
from ORCA.utils.FileName                        import cFileName
from ORCA.utils.Network                         import NormalizeMac

from ORCA.Globals import Globals


'''
<root>
  <repositorymanager>
    <entry>
      <name>Wake-On-LAN</name>
      <description language='English'>Interface to send a WOL command to device</description>
      <description language='German'>Interface ein WOL Kommando an ein Gerät zu senden</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/interfaces/wake_on_lan</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/interfaces/wake_on_lan.zip</sourcefile>
          <targetpath>interfaces</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

class cInterface(cBaseInterFace):

    # noinspection PyUnusedLocal
    # we us it, as it handles some configuration topics on connect
    class cInterFaceSettings(cBaseInterFaceSettings):
        pass

    def __init__(self):
        super().__init__()
        self.dSettings:Dict   = {}
        self.oSetting       = None

    def Init(self, uObjectName: str, oFnObject: Optional[cFileName] = None) -> None:
        super().Init(uObjectName=uObjectName, oFnObject=oFnObject)
        self.oObjectConfig.dDefaultSettings['Host']['active']                        = 'enabled'
        self.oObjectConfig.dDefaultSettings['MAC']['active']                         = 'enabled'

    def DoAction(self,oAction:cAction) -> eReturnCode:
        self.ShowDebug(uMsg='Request Action Wakeup')
        uConfigName:str = oAction.dActionPars.get('configname','')
        oSetting:cBaseInterFaceSettings = self.GetSettingObjectForConfigName(uConfigName=uConfigName)
        oSetting.Connect()
        oSetting.Disconnect()
        if oAction.dActionPars.get('commandname')=='power_on':
            uMac:str = oSetting.aIniSettings.uMAC
            # First the generic one (sufficient for single homed devices)
            if SendMagicPacket(uMac=uMac):
                Logger.debug(f'Magic packet sent to MAC {uMac} using {uWOLDefaultIP}')
            # and then to the subnet broadcast address of all interfaces (multihomed devices)
            # 255.255.255.255 is sent by the OS on one interface only (chosen by the routing table, even if the socket is bound to an interface)
            # A subnet broadcast address has exactly one route: the interface in that subnet
            try:
                aBroadcastIPs:List[str] = []
                for oNetworkInterfaceDetails in Globals.oNetworkDetails.aNetworkInterfaceDetails:
                    uInterfaceIP:str = oNetworkInterfaceDetails.V4.uIPAddress
                    uBroadcastIP:str = GetSubnetBroadcastV4(uIP=uInterfaceIP, uNetMask=oNetworkInterfaceDetails.V4.uNetMask, uBroadcast=oNetworkInterfaceDetails.V4.uBroadcast)
                    if uBroadcastIP == '' or uBroadcastIP in aBroadcastIPs:
                        continue
                    aBroadcastIPs.append(uBroadcastIP)
                    if SendMagicPacket(uMac=uMac, uIP=uBroadcastIP, uInterface=uInterfaceIP):
                        Logger.debug(f'Magic packet sent to MAC {uMac} using {uBroadcastIP} via interface {uInterfaceIP}')
            except Exception as e:
                Logger.error(f'Failed to send WOL Package to the network interfaces for MAC:{uMac} Error:{e}')
            return eReturnCode.Success
        else:
            Logger.error('wake_lan interface only supports the power_on command')
            return eReturnCode.Error


def GetSubnetBroadcastV4(*, uIP:str, uNetMask:str, uBroadcast:str) -> str:
    """
    Returns the subnet broadcast address of a network interface
    Returns an empty string, if the interface can't be used for WOL (no IPv4 address, loopback, no netmask)
    """
    if uIP == '' or uIP == '0.0.0.0':
        return ''
    try:
        if ipaddress.IPv4Address(uIP).is_loopback:
            return ''
        if uBroadcast != '' and uBroadcast != '0.0.0.0':
            return uBroadcast
        if uNetMask == '' or uNetMask == '0.0.0.0':
            return ''
        return str(ipaddress.IPv4Network(f'{uIP}/{uNetMask}', strict=False).broadcast_address)
    except ValueError:
        return ''


uWOLDefaultIP: str   = '255.255.255.255'
iWOLDefaultPort: int = 9


def CreateMagicPacket(uMac: str) -> bytes:
    bRet:bytes = b''
    try:
        uMac:str=NormalizeMac(uMac)
        bRet = bytes.fromhex('F' * 12 + uMac * 16)
    except Exception as e:
        Logger.error(f'failed to create magic packet for {uMac} {e}')
    return bRet


def SendMagicPacket(*, uMac:str, uIP:str = uWOLDefaultIP, iPort:int = iWOLDefaultPort, uInterface:str = '') -> bool:
    """ Sends the magic packet (IPv4 only). Returns True, if the packet has been sent """

    try:
        bPacket:bytes = CreateMagicPacket(uMac)
        if bPacket == b'':
            return False

        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as oSock:
            if uInterface != '':
                oSock.bind((uInterface, 0))
            oSock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            oSock.connect((uIP, iPort))
            oSock.send(bPacket)
        return True
    except Exception as e:
        if uInterface != '':
            Logger.error(f'Failed to send WOL Package for MAC:{uMac}, IP:{uIP} Interface:{uInterface} Error:{e}')
        else:
            Logger.error(f'Failed to send WOL Package for MAC:{uMac}, IP:{uIP} Error:{e}')
        return False

