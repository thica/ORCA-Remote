# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                        import Logger
import ORCA.utils.wait.Globals

from ORCA.Globals import Globals

__all__ = ['StopWait']

def StopWait() -> None:
    """
    Stops waiting
    """

    if ORCA.utils.wait.Globals.bOnPause:
        Logger.debug('System stop wait')
        ORCA.utils.wait.Globals.bOnPause = False
        Globals.oEvents.UnPauseQueue()
