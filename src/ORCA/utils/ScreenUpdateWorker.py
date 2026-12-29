# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Any
from typing import Callable
import threading
from ORCA.vars.Access import SetVar

def ScreenUpdateWorker(pFunction:Callable, uVarFlagName:str='',*args:Any, **kwargs:Any ) -> None:
    """
    """

    def Update_Screen(*largs):
        pass

    if not uVarFlagName:
        uVarFlagName = 'FLAG_UNTIL_FINISHED'
    kwargs['pUpate_Screen'] = Update_Screen
    kwargs['uVarFlagName'] = uVarFlagName
    SetVar(uVarName=uVarFlagName,oVarValue='')
    threading.Thread(target=pFunction, daemon=True,  args=args, kwargs=kwargs).start()

