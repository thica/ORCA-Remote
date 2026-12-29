# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Dict

from ifaddr import get_adapters

from kivy import Logger
from ORCA.utils.typeconvert import ToUnicode
from ORCA.vars.QueryDict    import TypedQueryDict

from ORCA.Globals import Globals


__all__ = ['GetInterfaceName']


def GetInterfaceName() -> TypedQueryDict:

    dRet:TypedQueryDict=TypedQueryDict()
    dRet.uPysicalAdapterName=''
    dRet.uOSAdapterName=''
    dRet.uOSAdapterNiceName=''

    try:

        aAdapters:List

        aAdapters = get_adapters()
        for oAdapter in aAdapters:
            # print ("IPs of network adapter " + oAdapter.nice_name)
            for oIP in oAdapter.ips:
                # print ("%s %s" % (oIP.ip,Globals.uIPAddressV4))
                # print (oIP)
                if oIP.ip == Globals.uIPAddressV4:
                    dRet.uPysicalAdapterName    = oAdapter.nice_name
                    dRet.uOSAdapterName         = ToUnicode(oAdapter.name)
                    dRet.uOSAdapterNiceName     = oIP.nice_name
                    return dRet

    except Exception as e:
        Logger.error('Error on GetInterfaceName:'+str(e))

    return dRet





