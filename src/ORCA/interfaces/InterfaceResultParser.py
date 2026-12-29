# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                             import annotations
from typing                                 import TYPE_CHECKING
from typing                                 import Tuple
from typing                                 import Union
from ORCA.utils.ParseResult                 import cResultParser
from ORCA.action.Action                     import cAction

if TYPE_CHECKING:
    from ORCA.interfaces.BaseInterfaceSettings  import cBaseInterFaceSettings
    from ORCA.interfaces.BaseInterface          import cBaseInterFace

class cInterFaceResultParser(cResultParser):
    """ Resultparser object for Interfaces  """
    def __init__(self,oInterFace:cBaseInterFace,uConfigName:str):
        super().__init__()
        self.oInterFace:cBaseInterFace                  = oInterFace
        self.uConfigName:str                            = uConfigName
        self.uObjectName                                = oInterFace.uObjectName
        self.uDebugContext                              = f'Interface {self.uObjectName}/{self.uConfigName}'
        self.uContext                                   = self.uObjectName + '/' + self.uConfigName
        self.oAction:cAction                            = Union[cAction,None]
        self.oSetting:Union[cBaseInterFaceSettings,None]= None

    def ParseResult(self,oAction,uResponse,oSetting) -> Tuple[str,str]:
        """

        :param cAction oAction: The Action object
        :param string uResponse: The response to parse
        :param cBaseInterFaceSettings oSetting: The interface setting of the action
        :return: The result of parse action
        """

        self.oAction      = oAction
        self.oSetting     = oSetting

        return self.Parse(uResponse=uResponse,
                          uGetVar=oAction.uGetVar,
                          uParseResultOption=oAction.uParseResultOption,
                          uGlobalDestVar=oAction.uGlobalDestVar,
                          uLocalDestVar=oAction.uLocalDestVar,
                          uTokenizeString=oAction.uParseResultTokenizeString,
                          uParseResultFlags=oAction.uParseResultFlags)
