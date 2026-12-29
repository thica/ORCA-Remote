# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from xml.etree.ElementTree  import Element
from xml.etree.ElementTree  import SubElement
from kivy.logger            import Logger

import ORCA.vars.Globals
from ORCA.Globals import Globals

from ORCA.utils.LogError                import LogError
from ORCA.utils.XML                     import LoadXMLFile
from ORCA.utils.XML                     import XMLPrettify
from ORCA.vars.Access                   import GetVar
from ORCA.vars.Access                   import SetVar

class cPersistence:

    def __init__(self):
        self.uCurrentPage:str = ''

    def Register(self):
        if Globals.bPersistence_OnSleep:
            Globals.oNotifications.RegisterNotification(uNotification='on_pause',  fNotifyFunction=self.Write, uDescription='Write Persistence File (Sleep)')
        if Globals.bPersistence_OnPageStart:
            Globals.oNotifications.RegisterNotification(uNotification='on_showpage', fNotifyFunction=self.Write, uDescription='Write Persistence File (Page Start)')
        Globals.oNotifications.RegisterNotification(uNotification='on_stopapp', fNotifyFunction=self.Kill, uDescription='Delete Persistence File')
        Globals.oNotifications.RegisterNotification(uNotification='on_resume', fNotifyFunction=self.Kill, uDescription='Delete Persistence File')

    def Write(self,**kwargs) -> None:

        return

        try:

            oVal: Element
            uContent: str
            uRoot: str

            if GetVar(uVarName='CURRENTPAGE') == GetVar(uVarName='FIRSTPAGE'):
                self.Kill(Dummy=True)
                return

            Logger.debug("Write Persistence data [vars]")

            oXMLRoot: Element = Element('persistence')
            oVal = SubElement(oXMLRoot, 'version')
            oVal.text = '1.00'
            ORCA.vars.Globals.Vars_Persistence_WriteToXMLNode(oXMLNode=oXMLRoot)

            # for oEntry in self.aRepManagerEntries:
            #    Logger.debug(f'Saving Repository-Entry [{oEntry.oFnEntry}]')

            oFSFile     = open(Globals.oFnPersistence.string, 'w')
            uContent    = XMLPrettify(oElem=oXMLRoot)
            oFSFile.write(uContent)
            oFSFile.close()

        except Exception as e:
            LogError(uMsg="Failed to write persistence data",oException=e)
            print (uContent)

    @staticmethod
    def Kill(**kwargs) -> None:
        Globals.oFnPersistence.Delete()

    @staticmethod
    def Read() -> None:
        try:
            Logger.debug('Read Persistence data [vars]')
            oXMLRoot: Element = LoadXMLFile(oFile=Globals.oFnPersistence)
            ORCA.vars.Globals.Vars_Persistence_ReadFromXMLNode(oXMLNode=oXMLRoot)
            SetVar(uVarName='PERSISTENCESTARTPAGE',oVarValue=GetVar(uVarName='CURRENTPAGE'))
        except Exception as e:
            LogError(uMsg="Failed to read persistence data",oException=e)
        cPersistence.Kill()

    @staticmethod
    def HasOldSession() -> bool:
        return Globals.oFnPersistence.Exists()
