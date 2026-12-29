# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime                           import datetime
from kivy.logger                        import Logger
import ORCA.utils.wait.Globals

__all__ = ['IsWaiting']

def IsWaiting() -> bool:
    """
    returns if we are in an interface wait state or app wait state
    """

    if ORCA.utils.wait.Globals.bOnPause:
        return True

    ORCA.utils.wait.Globals.oWaitLock.acquire()

    if ORCA.utils.wait.Globals.oWaitEndTime == ORCA.utils.wait.Globals.oWaitZeroTime:
        ORCA.utils.wait.Globals.oWaitLock.release()
        return False
    if datetime.now() > ORCA.utils.wait.Globals.oWaitEndTime:
        Logger.warning('Interface waiting timed out!!')
        ORCA.utils.wait.Globals.oWaitEndTime = ORCA.utils.wait.Globals.oWaitZeroTime
        ORCA.utils.wait.Globals.oWaitLock.release()
        return False
    ORCA.utils.wait.Globals.oWaitLock.release()
    return True
