# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger             import Logger
from ORCA.utils.typeconvert  import ToUnicode
from ORCA.Globals import Globals

try:
    # noinspection PyUnresolvedReferences
    from   plyer                 import vibrator
    Logger.info('plyer/vibrator available')
except Exception as e:
    Logger.info('plyer/vibrator not available')


def Vibrate(fDuration:float=0.05) -> bool:
    """ Vibrates a device """
    if Globals.bVibrate:
        try:
            vibrator.vibrate(fDuration)
        except NotImplementedError:
            pass
        except Exception as ex:
            uMsg='Globals: can\'t Vibrate:'+ToUnicode(ex)
            Logger.info (uMsg)
            return False
    return True