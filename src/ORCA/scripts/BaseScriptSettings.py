# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING
from ORCA.settings.BaseSettings         import cBaseSettings

if TYPE_CHECKING:
    from ORCA.scripts.BaseScript import cBaseScript

class cBaseScriptSettings(cBaseSettings):
    """ A base class for the script settings """
    def __init__(self, oScript:cBaseScript):
        # some default settings, which should be there even if not configured by the script
        # use the exact spelling as in the settings json

        super(cBaseScriptSettings,self).__init__(oScript)
        self.oScript                                            = oScript
        self.uConfigName                                        = 'SCRIPTDEFAULT'
        self.uType                                              = 'script'
