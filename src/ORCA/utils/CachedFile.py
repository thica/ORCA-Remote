# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Optional
from kivy.cache import Cache
from kivy.logger import Logger

from ORCA.utils.FileName import cFileName

__all__ = ['CachedFile', 'ClearCache']

uCacheName: str = 'CachedFiles'
Cache.register(category=uCacheName, timeout=120)


def CachedFile(*, oFileName: cFileName) -> str:
    """
    Returns the content of a file as string, using a cache if already loaded
    """
    uFileContent: Optional[str] = ''
    try:
        uFileContent = Cache.get(category=uCacheName, key=str(oFileName))
        if uFileContent is None:
            uFileContent = oFileName.Load()
            if uFileContent:
                Cache.append(category=uCacheName, key=str(oFileName), obj=uFileContent)
    except Exception as e:
        Logger.error(f'unable to load cached file: {str(oFileName)}: {str(e)}')

    return uFileContent


def ClearCache() -> None:
    """ Clears the cache and frees memory """
    Cache.remove(category=uCacheName)
