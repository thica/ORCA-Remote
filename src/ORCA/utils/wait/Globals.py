# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from threading  import Lock
from datetime   import datetime

bOnPause:bool     = False        # Flag to be used, if we wait.  Stops the Queue
oWaitLock:Lock    = Lock()       # Object used by Wait Function
oWaitEndTime:datetime = datetime(1900,1,1,0,0,0,0)
oWaitZeroTime:datetime = oWaitEndTime
