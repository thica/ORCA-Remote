# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Tuple
from typing import Dict

from ORCA.action.Action import cAction
from ORCA.utils.typeconvert  import ToDic
from ORCA.utils.ParseResult import cResultParser

__all__ = ['cEventScriptResultParser']

class cEventScriptResultParser(cResultParser):
    """ the result parser for actions """

    def __init__(self,oAction: cAction):
        super().__init__()
        self.oAction: cAction    = oAction
        uScriptName: str         = oAction.dActionPars.get('scriptname','')
        self.uDebugContext: str  = f'Action: {oAction.uActionName} , Script: {uScriptName}:'
        self.uContext: str       = f'{oAction.uActionName}/{uScriptName}'

    def ParseResult(self,*,uResponse: str, uParseOptions: str) -> Tuple[str,str]:
        """
        The parser function

        :param string uResponse: The response to parse
        :param string uParseOptions: A string representing the parse options (string of a dict)
        :return: The result of the parsing
        """
        if uParseOptions!= '':
            dParseOptions: Dict               = ToDic(uParseOptions)
            uGetVar: str                      = dParseOptions.get('getvar','')
            uGlobalDestVar: str               = dParseOptions.get('gdestvar','')
            uLocalDestVar: str                = dParseOptions.get('ldestvar','')
            uParseResultOption: str           = dParseOptions.get('parseoption','store')
            uParseResultTokenizeString: str   = dParseOptions.get('parsetoken',':')
            uParseResultFlags: str            = dParseOptions.get('parseflags', '')

            return self.Parse(uResponse=uResponse,
                              uGetVar=uGetVar,
                              uParseResultOption=uParseResultOption,
                              uGlobalDestVar=uGlobalDestVar,
                              uLocalDestVar=uLocalDestVar,
                              uTokenizeString=uParseResultTokenizeString,
                              uParseResultFlags=uParseResultFlags)
        return "",""
