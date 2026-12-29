# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

# noinspection PyUnresolvedReferences
from jnius                  import autoclass
# noinspection PyUnresolvedReferences
from jnius                  import cast
# noinspection PyUnresolvedReferences
from android                import mActivity
from kivy.logger            import Logger

from ORCA.utils.LogError    import LogError

__all__ = ['SystemIsOnline']


def SystemIsOnline() -> bool:
    """
    verifies, if the system has a network connection by system APIs (not by ping)
    Any active network counts (wifi, ethernet, mobile), internet access is not required,
    as ORCA mainly talks to devices in the local network
    returns true, if the check fails
    """
    try:
        Context              = autoclass('android.content.Context')
        NetworkCapabilities  = autoclass('android.net.NetworkCapabilities')
        oConnectivityManager = cast('android.net.ConnectivityManager', mActivity.getSystemService(Context.CONNECTIVITY_SERVICE))

        oNetwork = oConnectivityManager.getActiveNetwork()
        if oNetwork is None:
            Logger.debug('Android network connectivity: no active network')
            return False

        oCapabilities = oConnectivityManager.getNetworkCapabilities(oNetwork)
        if oCapabilities is None:
            Logger.debug('Android network connectivity: no capabilities for the active network')
            return False

        for uTransport in ('TRANSPORT_WIFI', 'TRANSPORT_ETHERNET', 'TRANSPORT_CELLULAR'):
            if oCapabilities.hasTransport(getattr(NetworkCapabilities, uTransport)):
                Logger.debug(f'Android network connectivity: online ({uTransport})')
                return True

        Logger.debug('Android network connectivity: active network without wifi, ethernet or mobile transport')
        return False

    except Exception as e:
        LogError(uMsg='SystemIsOnline:', oException=e)
        return True
