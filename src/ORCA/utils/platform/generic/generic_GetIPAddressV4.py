# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Tuple

import select
import socket
import threading

from kivy                           import Logger
from ORCA.utils.LogError            import LogError

__all__ = ['GetIPAddressV4']

# Returned, if no address can be detected
uLocalHost:str = '127.0.0.1'

# Targets to detect the outgoing interface. No data is sent, connect() on a UDP socket only selects the route.
# Normal unicast addresses are used on purpose:
# - 10.255.255.255 is the broadcast address of 10.0.0.0/8, connect() fails there without SO_BROADCAST
# - port 0 is rejected by some platforms (e.g. Windows)
aRouteTargets:List[Tuple[str, int]] = [('8.8.8.8', 80), ('1.1.1.1', 80), ('192.168.255.254', 80)]

# Port and timeout for the broadcast fallback
iFallbackPort:int      = 18888
fFallbackTimeout:float = 1.0


def GetIPAddressV4() -> str:
    """ Returns the local IPv4 address of the interface, which is used for outgoing connections """
    uRet:str = GetLocalIPV4_Route()
    if not uRet:
        uRet = GetLocalIPV4_FallBack()
    Logger.debug(f'GetIPAddressV4: {uRet}')
    return uRet


def _IsUsable(uIP:str) -> bool:
    """ True, if the address is a real local address (not empty, not loopback, not 0.0.0.0) """
    return bool(uIP) and not uIP.startswith('127.') and uIP != '0.0.0.0'


def GetLocalIPV4_Route() -> str:
    """
    Fast detection: asks the OS which local address it would use to reach a target
    Returns an empty string, if no route exists (e.g. no network at all)
    """
    for tTarget in aRouteTargets:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as oSocket:
                oSocket.connect(tTarget)
                uIP:str = oSocket.getsockname()[0]
            if _IsUsable(uIP):
                return uIP
        except Exception as e:
            Logger.debug(f'GetLocalIPV4_Route: No route to {tTarget[0]}: {e}')
    return ''


def GetLocalIPV4_FallBack() -> str:
    """
    Slow detection: sends a broadcast to itself and reads the sender address
    Only used, if the route detection fails
    """
    aIP:List[str] = []

    def UdpListeningServer() -> None:
        """ Receives the own broadcast (stops after fFallbackTimeout at the latest) """
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as oInSocket:
                oInSocket.bind(('0.0.0.0', iFallbackPort))
                oInSocket.setblocking(False)
                aReady, _, _ = select.select([oInSocket], [], [], fFallbackTimeout)
                if aReady:
                    bMsg, tAddress = oInSocket.recvfrom(1024)
                    if bMsg == b'ORCAIPREQUEST':
                        aIP.append(tAddress[0])
        except Exception as exc:
            LogError(uMsg='GetLocalIPV4_FallBack:UdpListeningServer:', oException=exc)

    try:
        Logger.debug('Using broadcast to detect V4 IP Address')
        # daemon: the thread never blocks the app exit
        oThread:threading.Thread = threading.Thread(target=UdpListeningServer, daemon=True)
        oThread.start()
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as oOutSocket:
            oOutSocket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            for _ in range(10):
                if aIP or not oThread.is_alive():
                    break
                oOutSocket.sendto(b'ORCAIPREQUEST', ('255.255.255.255', iFallbackPort))
                oThread.join(0.1)
        oThread.join(fFallbackTimeout)
        if aIP and _IsUsable(aIP[0]):
            return aIP[0]
    except Exception as e:
        LogError(uMsg='GetLocalIPV4_FallBack:', oException=e)

    Logger.warning(f'GetIPAddressV4: Can\'t detect the local IPv4 address, using {uLocalHost}')
    return uLocalHost
