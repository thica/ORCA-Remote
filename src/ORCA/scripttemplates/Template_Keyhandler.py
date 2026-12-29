# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from typing import Union

from ORCA.scripts.BaseScript import cBaseScript
from ORCA.Globals import Globals

class cKeyhandlerTemplate(cBaseScript):
    """ template class for discover scripts """
    def __init__(self):
        cBaseScript.__init__(self)
        self.uType:str      = 'KEYHANDLER'
        self.iHash:int      = 0
        self.uObjectName    = 'Script Keyhandler'

    def RunScript(self, *args, **kwargs) -> Union[Dict,None]:
        """ main entry point to run the script """
        super().RunScript(*args, **kwargs)
        if 'register' in args or kwargs.get('caller')=='appstart':
            return self.Register(*args,**kwargs)
        elif 'unregister' in args:
            return self.UnRegister(*args,**kwargs)
        return None

    # noinspection PyUnusedLocal
    def Register(self,*args,**kwargs) -> None:
        self.iHash=Globals.oNotifications.RegisterNotification(uNotification='on_key',fNotifyFunction=self.HandleKey,uDescription=self.uObjectName, aValueLinks=[{'in':'key','out':'key'}])
        return None

    # noinspection PyUnusedLocal
    def UnRegister(self,*args,**kwargs) -> None:
        Globals.oNotifications.UnRegisterNotification_ByHash(iHash=self.iHash)
        return None

    def HandleKey(self,**kwargs) -> Dict[str,str]:
        return {}
