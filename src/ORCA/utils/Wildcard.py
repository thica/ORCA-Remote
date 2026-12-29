# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

__all__ = ['MatchWildCard']

import fnmatch

def MatchWildCard(*,uValue:str,uMatchWithWildCard:str) -> bool:
    """
    Checks, if a value matches a pattern with wildcards (case sensitive)
    * matches any number of characters, ? matches a single character
    All other characters are taken literally (also '[' and ']', unlike fnmatch)

    :param uValue: The value to check
    :param uMatchWithWildCard: The pattern
    :return: True, if the value matches the pattern
    """
    # '[' would start a character class in fnmatch: '[[]' matches a literal '['
    return fnmatch.fnmatchcase(uValue, uMatchWithWildCard.replace('[', '[[]'))

