# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from os.path                    import normpath
from ORCA.utils.typeconvert     import ToUnicode

def ToPath(uPath:str) -> str:
    """ converts a path to a valid os specific path string (unix style vewrsion)"""
    if uPath:
        #Normpath does not convert from backslash to slash on non win environment
        return ToUnicode(normpath(uPath).replace('\\', '/'))
    return uPath
