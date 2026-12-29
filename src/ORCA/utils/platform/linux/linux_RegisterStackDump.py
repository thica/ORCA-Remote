# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2026-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.utils.platform.generic._generic_RegisterStackDumpOnSignal import RegisterStackDumpOnSignal

def RegisterStackDump() -> bool:
    """ Registers SIGUSR2 to dump the python stacks of all threads (diagnosis of a hanging app) """
    return RegisterStackDumpOnSignal()
