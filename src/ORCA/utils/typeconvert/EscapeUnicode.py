# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import html
from ORCA.utils.typeconvert.ToUnicode  import ToUnicode


def UnEscapeUnicode(uObj:str) -> str:
    """
    Converts unicode escapes (html escapes) into unicode values

    :rtype: str
    :param uObj: The unicode string to unescape unicode (html) escapes
    :return: Unescaped unicode value
    """

    return html.unescape(uObj)


def EscapeUnicode(uObj:str) -> str:
    """
    Escapes unicode character (non ASCII) to html escapes

    :rtype: str
    :param str uObj: The unicode string to escape unicode  values
    :return: Escaped unicode value (should be ASCII conform)
    """

    return ToUnicode(uObj.encode('ascii', 'xmlcharrefreplace'))
