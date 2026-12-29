# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path                    import normpath

def ToPath(uPath:str) -> str:
    """ converts a path to a valid os specific path string (Windows Style Version)"""
    if uPath:
        #Normpath does not convert from backslash to slash on non win environment
        return normpath(uPath.replace('/','\\'))
    return uPath
