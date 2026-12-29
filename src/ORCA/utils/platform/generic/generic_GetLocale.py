# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Tuple
import locale

def GetLocale() -> str:
    """ gets the locale / language from the system """
    uCurrent:str   = 'English'

    try:
        tCurrent:Tuple = locale.getlocale()
        if 'de_' in tCurrent[0]:
            uCurrent='German'
    except Exception:
        pass
    return uCurrent

