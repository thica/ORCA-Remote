# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                                     import Dict
from typing                                     import List

from dataclasses                                import dataclass

__all__ = ['cBaseTrigger','dTriggers']

@dataclass
class cBaseTrigger:
    """ a trigger representation """
    uTriggerAction:str             = ''
    uTriggerName:str               = ''
    uGetVar:str                    = ''
    uRetVar:str                    = ''
    uGlobalDestVar:str             = ''
    uLocalDestVar:str              = ''
    uInterfaceName:str             = ''
    # just to have them defined, no usage
    uCmd:str                       = ''
    # for future extension
    uConfigName:str                = ''

dTriggers:Dict[str,List[cBaseTrigger]]             = {}