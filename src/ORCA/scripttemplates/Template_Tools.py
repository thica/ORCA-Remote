# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from typing import Union
from ORCA.scripts.BaseScript import cBaseScript
from ORCA.utils.FileName import cFileName

from ORCA.Globals import Globals

class cToolsTemplate(cBaseScript):
    """ template class for discover scripts """
    def __init__(self):
        cBaseScript.__init__(self)
        self.uType:str                      = 'TOOLS'
        self.iHash:int                      = 0
        self.oFnXML:Union[cFileName,None]   = None
        # self.aScriptSettingPlugins        = []

    def Init(self,uObjectName:str,oFnObject:Union[cFileName,str]=None) -> None:
        cBaseScript.Init(self,uObjectName,oFnObject)
        self.oFnXML     = cFileName(Globals.oScripts.dScriptPathList[self.uObjectName])+'script.xml'

    def RunScript(self, *args, **kwargs) -> Union[Dict,None]:
        """ main entry point to run the script """
        super().RunScript(*args, **kwargs)
        if 'register' in args or kwargs.get('caller')=='appstart':
            return self.Register(*args,**kwargs)
        elif 'unregister' in args:
            return self.UnRegister(*args,**kwargs)
        return None

    def Register(self,*args,**kwargs) -> None:
        return None

    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def UnRegister(self,*args,**kwargs) -> None:
        return None
