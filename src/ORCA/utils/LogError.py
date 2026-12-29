# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import traceback
from typing import Any
from kivy.logger            import Logger

__all__ =['LogError','LogErrorSmall']


def LogErrorSmall(*,uMsg:str, oException:Any=None) ->str:
    """
    Same as LogError , but without stacktrace
    :param uMsg:
    :param oException:
    :return:
    """
    return LogError(uMsg=uMsg, oException=oException, bTrackStack=False)

def LogError(*,uMsg:str, oException:Any=None, bTrackStack:bool = False)-> str:

    """ Logging an error with traceback """

    if uMsg is None:
        uMsg = ''

    uStackText:str  = ''
    uRet:str        = uMsg
    uRet2:str

    if bTrackStack:
        if oException is not None:
            uStackText = traceback.format_exc()
        else:
            uStackText = ''.join(traceback.format_list(traceback.extract_stack())[:-2])

    if oException is not None:
        uRet=uMsg+' : '+str(oException)

    if bTrackStack:
        uRet2 = uRet+ '\n\n'+uStackText
    else:
        uRet2 = uRet

    Logger.error (uRet2)
    return uRet
