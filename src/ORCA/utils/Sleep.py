# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from time                   import sleep

__all__ = ['fSleep']

def fSleep(*,fSeconds:float,bTick:bool=False) -> None:
    """ sleeps for a given time in seconds """
    sleep(fSeconds)
    if bTick:
        pass
