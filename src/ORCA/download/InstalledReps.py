# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

__all__ = ['cInstalledReps']

from dataclasses import dataclass

@dataclass
class cInstalledReps:
    """ A class representing an installed repository"""
    uType:str    = ''
    uName:str    = ''
    iVersion:int = 0
    # the (unreplaced) url of the repository source, the item has been installed from
    uSource:str  = ''

    def __str__(self) -> str:
        return self.uType
