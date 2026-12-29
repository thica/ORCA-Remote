# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Determines the type of an address.

Supported formats:
    http://host/path, https://host/path
    ftp://host/path
    Script: a dict string with a runscript action, e.g. '{"string":"runscript","scriptname":"..."}' (may be url quoted)
    GitHub: "Owner/Repo" or "Owner/Repo:Part/Of/Repository"
            e.g. "thica/ORCA-Remote:Repos/foo"

Return value: tuple (eAddressType, str), e.g. (eAddressType.GITHUB, 'GITHUB')
"""

import re
from enum import Enum
from enum import auto
from typing import Optional, Tuple
from urllib.parse import urlsplit
from urllib.parse import unquote


class eAddressType(Enum):
    UNKNOWN = auto()
    FTP = auto()
    HTTP = auto()
    GITHUB = auto()
    SCRIPT = auto()


# Owner: letters, digits, hyphen | Repo: letters, digits, '-', '_', '.'
# Optional ":<path>" as third part, pointing into the repository
oRegExGithub = re.compile(
    r'^(?P<owner>[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)'
    r'/(?P<repo>[A-Za-z0-9._-]+)'
    r'(?::(?P<path>.*))?$'
)


def DetectUrlType(uAddress: str) -> Tuple[eAddressType, str]:
    """
    Determines the type of the given address.

    :param uAddress: address string (http(s), ftp or github)
    :return: tuple of eAddressType and the type name in upper case
    """
    uAddress = str(uAddress).strip()
    if not uAddress:
        return MakeResult(eAddressType.UNKNOWN)

    if IsScriptAddress(uAddress):
        return MakeResult(eAddressType.SCRIPT)

    uScheme:str = uAddress.split(':', 1)[0].lower()

    if uScheme in ('http', 'https', 'ftp') and '://' in uAddress:
        # A host must be present
        if not urlsplit(uAddress).netloc:
            return MakeResult(eAddressType.UNKNOWN)
        if uScheme == 'ftp':
            return MakeResult(eAddressType.FTP)
        return MakeResult(eAddressType.HTTP)

    if oRegExGithub.match(uAddress):
        return MakeResult(eAddressType.GITHUB)

    return MakeResult(eAddressType.UNKNOWN)


def IsScriptAddress(uAddress: str) -> bool:
    """
    Checks, if the address is a script call: a dict string with a runscript action (may be url quoted)

    :param uAddress: address string (already stripped)
    :return: True, if it is a script call
    """
    uUnquoted:str = unquote(uAddress).strip()
    return uUnquoted.startswith('{') and 'runscript' in uUnquoted


def MakeResult(eType: eAddressType) -> Tuple[eAddressType, str]:
    """ Returns the result tuple. Enum member names are already upper case: 'UNKNOWN', 'FTP', 'HTTP', 'GITHUB', 'SCRIPT' """
    return eType, eType.name


def SplitGithubAddress(uAddress: str) -> Optional[Tuple[str, str, str]]:
    """
    Splits a GitHub address into (owner, repo, path).
    Returns None if the address is not a valid GitHub address.
    """
    oMatch = oRegExGithub.match(uAddress.strip())
    if not oMatch:
        return None
    return oMatch.group('owner'), oMatch.group('repo'), oMatch.group('path') or ''

