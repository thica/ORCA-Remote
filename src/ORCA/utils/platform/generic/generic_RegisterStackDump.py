# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2026-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

def RegisterStackDump() -> bool:
    """ Not supported on this platform (no SIGUSR2) """
    return False
