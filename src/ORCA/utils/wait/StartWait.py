# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime                           import datetime
from datetime                           import timedelta
from kivy.logger                        import Logger
from ORCA.utils.Sleep                   import fSleep
import ORCA.utils.wait.Globals

__all__ = ['StartWait']

def StartWait(iWaitTime:int=-1) -> None:
    """
    wait function for interfaces / and to stop the queue if necessary
    iWaitTime 0: Stops Wait and let the status pass thought
    iWaittime -1: Sets the App on Pause
    iWaittime > 0: Holds the queue for the given time
    """

    if iWaitTime == -1:
        ORCA.utils.wait.Globals.bOnPause = True
        Logger.debug('System start wait')
        return

    ORCA.utils.wait.Globals.oWaitLock.acquire()  # will block if lock is already held

    if iWaitTime == 0:
        ORCA.utils.wait.Globals.oWaitEndTime = ORCA.utils.wait.Globals.oWaitZeroTime
        fSleep(fSeconds=0.01)
    else:
        ORCA.utils.wait.Globals.oWaitEndTime = datetime.now() + timedelta(milliseconds=iWaitTime)

    ORCA.utils.wait.Globals.oWaitLock.release()
