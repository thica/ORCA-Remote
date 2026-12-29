# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger            import Logger
# noinspection PyUnresolvedReferences
from jnius                  import autoclass

def GetLocale() -> str:
    """ gets the locale / language from the system """
    uCurrent:str = 'English'
    uOurlocale:str = 'en'

    try:
        Logger.debug('Attempting to get default locale from Java...')
        JavaUtilLocale = autoclass('java.util.Locale')
        jlocale = JavaUtilLocale
        uOurlocale = jlocale.getDefault().getLanguage()
    except Exception:
        Logger.debug('Unable to get locale from Java...')
    Logger.debug('Javalocale:'+uOurlocale)

    if uOurlocale == 'de':
        uCurrent='German'
    return uCurrent
