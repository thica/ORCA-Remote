# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

# noinspection PyUnresolvedReferences
from jnius                      import autoclass
# noinspection PyUnresolvedReferences
from android                    import mActivity
# noinspection PyUnresolvedReferences
from android.runnable           import run_on_ui_thread
from kivy.logger                import Logger

from ORCA.utils.LogError        import LogError

__all__ = ['MakeFullScreen']


def MakeFullScreen() -> bool:
    """
    Hides the status bar
    The work is done asynchronously on the Android UI thread, so the return value only
    tells, that the request has been scheduled (errors are written to the log)
    """
    Logger.debug('Bringing the app to fullscreen')
    _MakeFullScreenOnUiThread()
    return True


@run_on_ui_thread
def _MakeFullScreenOnUiThread() -> None:
    """ Runs on the Android UI thread, window flags must not be changed from other threads """
    try:
        oWindow = mActivity.getWindow()
        Version = autoclass('android.os.Build$VERSION')

        if Version.SDK_INT >= 30:
            # Android 11+: FLAG_FULLSCREEN is deprecated, the WindowInsetsController replaces it
            oController = oWindow.getInsetsController()
            if oController is not None:
                WindowInsetsType       = autoclass('android.view.WindowInsets$Type')
                WindowInsetsController = autoclass('android.view.WindowInsetsController')
                oController.hide(WindowInsetsType.statusBars())
                # Swiping from the edge shows the status bar temporarily
                oController.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE)
                return

        LayoutParams = autoclass('android.view.WindowManager$LayoutParams')
        oWindow.addFlags(LayoutParams.FLAG_FULLSCREEN)

    except Exception as e:
        LogError(uMsg='MakeFullScreen:', oException=e)