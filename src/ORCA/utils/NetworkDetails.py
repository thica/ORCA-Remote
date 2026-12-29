# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                         import List
from ORCA.utils.NetworkInterfaceDetails import cNetworkInterfaceDetails
from ORCA.utils.platform             import OS_GetNetworkInterfaceDetails
from ORCA.vars.Access               import SetVar

from ORCA.Globals import Globals

__all__ = ['cNetworkDetails']

class cNetworkDetails:
    def __init__(self):
        self.aNetworkInterfaceDetails:List[cNetworkInterfaceDetails] = []
    def Init(self):
        oNetworkInfaceDetails:cNetworkInterfaceDetails
        self.aNetworkInterfaceDetails=OS_GetNetworkInterfaceDetails()
        for oNetworkInfaceDetails in self.aNetworkInterfaceDetails:
            if oNetworkInfaceDetails.bDefault:
                oNetworkInfaceDetails.Dump()
                self.SetVars(oNetworkInfaceDetails)
                break
    @staticmethod
    def SetVars(oNetworkInfaceDetails:cNetworkInterfaceDetails):

        Globals.uIPAddressV4                = oNetworkInfaceDetails.V4.uIPAddress
        Globals.uIPGateWayV4                = oNetworkInfaceDetails.V4.uGateWay
        Globals.uIPSubNetV4                 = oNetworkInfaceDetails.V4.uNetMask

        Globals.uIPAddressV6Full            = oNetworkInfaceDetails.V6.uIPAddress
        Globals.uIPAddressV6                = Globals.uIPAddressV6Full.split('%')[0]
        Globals.uIPGateWayV6                = oNetworkInfaceDetails.V6.uGateWay
        Globals.uIPSubNetV6                 = oNetworkInfaceDetails.V6.uNetMask

        Globals.uIPInterfaceName_OS         = oNetworkInfaceDetails.uAdapterName
        Globals.uIPInterfaceName_Phys       = oNetworkInfaceDetails.uPysicalAdapterName
        Globals.uIPInterfaceName_Nice       = oNetworkInfaceDetails.uAdapterNiceName

        Globals.uMACAddressColon            = oNetworkInfaceDetails.uMacAddressColon
        Globals.uMACAddressDash             = oNetworkInfaceDetails.uMacAddressDash

        SetVar(uVarName='IP_ADDRESSV4',          oVarValue=Globals.uIPAddressV4)
        SetVar(uVarName='IP_GATEWAYV4',          oVarValue=Globals.uIPGateWayV4)
        SetVar(uVarName='IP_SUBNETV4',           oVarValue=Globals.uIPSubNetV4)
        SetVar(uVarName='IP_ADDRESSV6',          oVarValue=Globals.uIPAddressV6)
        SetVar(uVarName='IP_ADDRESSV6FULL',      oVarValue=Globals.uIPAddressV6Full)
        SetVar(uVarName='IP_GATEWAYV6',          oVarValue=Globals.uIPGateWayV6)
        SetVar(uVarName='IP_SUBNETV6',           oVarValue=Globals.uIPSubNetV6)
        SetVar(uVarName='IP_INTERFACENAME_OS',   oVarValue=Globals.uIPInterfaceName_OS)
        SetVar(uVarName='IP_INTERFACENAME_PHYS', oVarValue=Globals.uIPInterfaceName_Phys)
        SetVar(uVarName='IP_INTERFACENAME_NICE', oVarValue=Globals.uIPInterfaceName_Nice)
        SetVar(uVarName='MAC_ADDRESS_COLON',     oVarValue=Globals.uMACAddressColon)
        SetVar(uVarName='MAC_ADDRESS_DASH',      oVarValue=Globals.uMACAddressDash)
