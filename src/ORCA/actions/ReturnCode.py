# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from enum                               import Enum

__all__ = ['eReturnCode']

class eReturnCode(Enum):
    Nothing     = -2
    Error       =  1
    Success     =  0
    NotFound    = -3
    Unknown     = -4

    def __str__(self):
        return str(self.value)

