# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2026-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import faulthandler
import os
import signal

import kivy
from kivy.logger import Logger

__all__ = ['RegisterStackDumpOnSignal']

# The file must stay open as long as the handler is registered
oStackDumpFile = None

def RegisterStackDumpOnSignal() -> bool:
    """
    Registers a handler for SIGUSR2, which writes the python stacks of all threads into <kivy home>/stackdump.txt
    Used to diagnose a hanging app, e.g. on Android: adb shell run-as <package> kill -USR2 <pid>
    The file is not in the log folder, because kivy purges all files there
    SIGUSR1 can not be used: on Android the runtime (ART) blocks it in all threads and uses it to trigger a GC
    """
    global oStackDumpFile
    try:
        uFileName:str = os.path.join(kivy.kivy_home_dir, 'stackdump.txt')
        oStackDumpFile = open(uFileName, 'a', encoding='utf-8')
        faulthandler.register(signal.SIGUSR2, file=oStackDumpFile, all_threads=True)
        Logger.info(f'Stack dump on SIGUSR2 registered: {uFileName}')
        return True
    except Exception as e:
        Logger.warning(f'Could not register stack dump on SIGUSR2: {e}')
        return False
