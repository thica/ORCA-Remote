# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger import Logger

__all__ = ['cNetworkInterfaceDetails']

class cNetworkInterfaceDetails:

    class cIPDetails:
        def __init__(self):
            self.uIPAddress:str = ''
            self.uGateWay:str = ''
            self.uNetMask:str = ''
            self.uBroadcast:str = ''


    def __init__(self):
        self.uInternalID:str = ''
        self.uPysicalAdapterName:str = 'Phys-Unknown'
        self.uAdapterName:str = 'Unknown'
        self.uAdapterNiceName:str = 'Unknown Adapter'
        self.bDefault: bool = False
        self.uMacAddressColon: str = '00:00:00:00:00:00'
        self.uMacAddressDash: str = '00-00-00-00-00-00'
        self.V4 = self.cIPDetails()
        self.V6 = self.cIPDetails()
        # some default values (should be fetched OS specific)
        self.V4.uBroadcast = '0.0.0.0'
        self.V4.uIPAddress = '0.0.0.0'
        self.V4.uGateWay   = '0.0.0.0'
        self.V4.uNetMask   = '0.0.0.0'
        # self.V6.uNetMask   = 'ffff:ffff:ffff:ffff::/64'
        self.V6.uNetMask   = ''

    def Dump(self):
        Logger.debug(f'*** Dumping Network Information ****')
        Logger.debug(f'Net: Physical Name: {self.uPysicalAdapterName}')
        Logger.debug(f'Net: Nice Name:     {self.uAdapterNiceName}')
        Logger.debug(f'Net: Adapter Name:  {self.uAdapterName}')
        Logger.debug(f'Net: Adapter ID:    {self.uInternalID}')
        Logger.debug(f'Net: MAC-Dash:      {self.uMacAddressDash}')
        Logger.debug(f'Net: MAC-Colon:     {self.uMacAddressColon}')
        Logger.debug(f'Net: Default:       {self.bDefault}')
        Logger.debug(f'Net: V4 Address:    {self.V4.uIPAddress}')
        Logger.debug(f'Net: V4 Netmask:    {self.V4.uNetMask}')
        Logger.debug(f'Net: V4 Broadcast:  {self.V4.uBroadcast}')
        Logger.debug(f'Net: V4 Gateway:    {self.V4.uGateWay}')
        Logger.debug(f'Net: V6 Address:    {self.V6.uIPAddress}')
        Logger.debug(f'Net: V6 Netmask:    {self.V6.uNetMask}')
        Logger.debug(f'Net: V6 Broadcast:  {self.V6.uBroadcast}')
        Logger.debug(f'Net: V6 Gateway:    {self.V6.uGateWay}')
        Logger.debug(f'****************************************')

