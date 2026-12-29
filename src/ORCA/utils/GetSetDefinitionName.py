# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Tuple
from ORCA.definition.DefinitionContext import SetDefinitionContext

def GetSetDefinitionName(*,uText:str) ->Tuple:
    """
    Gets the definitionname from a string and sets the definitioncontext
    :param uText:
    :return: A Tuple of definitionname and long definition description
    """
    uRet:str = ''
    iLoc2:int
    iLoc:int = uText.find('[')
    if not iLoc == -1:
        iLoc2= uText.find(']',iLoc)
        if not iLoc2 == -1:
            uRet=uText[iLoc+1:iLoc2]
            if not uRet=='':
                SetDefinitionContext(uDefinitionName=uRet)
                uText=uText[:iLoc]+uText[iLoc2+1:]

    return uRet,uText
