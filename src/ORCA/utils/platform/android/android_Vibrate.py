# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

# This is an replacement for the broken plyer code
# can be removed, if plyer is working again

'''Implementation Vibrator for Android.'''


try:
    from kivy.logger                          import Logger
    # noinspection PyUnresolvedReferences
    from jnius                                import autoclass
    # noinspection PyUnresolvedReferences
    from plyer.platforms.android              import activity
    # noinspection PyUnresolvedReferences
    from plyer                                import vibrator as Vibrator

    Context             = autoclass('android.content.Context')
    vibrator            = activity.getSystemService(Context.VIBRATOR_SERVICE)
    VibrationEffect     = autoclass('android.os.VibrationEffect')
except Exception as e1:
    Logger.error('Can\'t load Android Vibrator from jnius:'+str(e1))

from ORCA.Globals import Globals

def Vibrate(fDuration:float=0.05) -> None:
    """ Vibrates a device """

    if Globals.bVibrate:
        try:
            Vibrator.vibrate(fDuration)
        except Exception:
            try:
                vibrator.vibrate(VibrationEffect.createOneShot(1000 * fDuration, VibrationEffect.DEFAULT_AMPLITUDE))
            except Exception as e:
                Logger.error('Error in Vibrate:'+str(e))
