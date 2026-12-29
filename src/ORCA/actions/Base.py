# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__             import annotations
from typing                 import TYPE_CHECKING
if TYPE_CHECKING:
    from ORCA.action.Events import cEvents

__all__ = ['cEventActionBase']

class cEventActionBase:
    """ All Actions for the event dispatcher """
    def __init__(self, oEventDispatcher:cEvents):
        self.oEventDispatcher:cEvents  = oEventDispatcher

