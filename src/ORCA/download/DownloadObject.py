# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from typing import Any
import json

__all__ = ['cDownLoadObject']


class cDownLoadObject:
    """ Representation of a single object to download"""
    def __init__(self):
        self.dPars:Dict[str,Any] =    { 'Url'     : '',
                                        'Dest'    : '',
                                        'Target'  : '',
                                        'Type'    : '',
                                        'Name'    : '',
                                        'Version' : 0,
                                        'Decode'  : True,
                                        'Finalize': '',
                                        'Source'  : ''}
    def ToString(self) -> str:
        """ Dumps the pars of the object """
        return json.dumps(self.dPars)
    def FromString(self,*,uPars:str) -> None:
        """ loads the parameters from a json string """
        self.dPars=json.loads(uPars)
