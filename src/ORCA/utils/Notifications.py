# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing             import Dict
from typing             import List
from typing             import Callable
from typing             import Optional

from copy               import copy
from kivy.logger        import Logger
from ORCA.Globals import Globals
from ORCA.action.ActionType import eReplaceOption

__all__ = ['cNotifications']

class cNotifications:
    """ Class for in App communication """
    def __init__(self):
        self.dNotifications:Dict[str,List]     = {}
        self.dNotificationsHash:Dict[int,Dict] = {}
        self.dFilterPageNames:Dict[str,int]    = {}

    def RegisterNotification(self,*, uNotification:str, fNotifyFunction:Callable, uDescription:str='', bQuiet:bool=False, aValueLinks:Optional[List[Dict]]=None, **kwargs) -> int:
        """
        Registers a notification

        :param uNotification: The notification name
        :param fNotifyFunction: The function to be called, if the notification is triggered
        :param uDescription: A notification description(for debugging purposes)
        :param bQuiet: Flag, if true, no debug message will be triggered on notification
        :param aValueLinks: Dict of chained values to passed through chained notification, format "in:name / out:name"
        :param kwargs: args to pass through the notification
        :return:
        """
        if aValueLinks is None:
            aValueLinks = []

        dArgs:Dict                       = copy(kwargs)
        dArgs['notificationdescription'] = uDescription
        dArgs['notification']            = uNotification
        iHash:int                        = hash(repr(dArgs)+repr(fNotifyFunction))
        uFilterPageName:str              = kwargs.get('filterpagename','')
        aNotificationFunctions:List      = self.dNotifications.get(uNotification, [])

        if iHash in self.dNotificationsHash:
            Logger.warning(f'Duplicate notification registration {uNotification}:{dArgs["notificationdescription"]}, replacing old one')

        dEntry:Dict = {'function':fNotifyFunction,'args':dArgs,'hash':iHash,'quiet':bQuiet,'valuelinks': aValueLinks}
        if not dEntry in aNotificationFunctions:
            aNotificationFunctions.append(dEntry)
        self.dNotifications[uNotification]  = aNotificationFunctions
        self.dNotificationsHash[iHash]      = dEntry
        if uFilterPageName:
            self.dFilterPageNames[f"{uNotification}_{uFilterPageName}"] = iHash

        return iHash

    def UnRegisterNotification_ByHash(self,*,iHash:int) -> None:
        """
        Unregisters an registered notification. The notification needs to be identified by the hash, when it has been created
        :param int iHash: The hash to identify the notification
        :return: Nothing
        """
        dEntry:Optional[Dict] = self.dNotificationsHash.get(iHash,None)

        if dEntry is not None:
            uNotification:str            = dEntry['args']['notification']
            aNotificationFunctions:List  = self.dNotifications.get(uNotification, [])
            aNotificationFunctions.remove(dEntry)
            del self.dNotificationsHash[iHash]
            uFilterPageName:str = dEntry['args'].get('filterpagename','')
            uFilterKey:str = uNotification+'_'+uFilterPageName
            if uFilterKey in self.dFilterPageNames:
                del self.dFilterPageNames[uFilterKey]
        else:
            Logger.error('Tried to de-register notification with wrong hash')

    def UnRegisterNotifications_ByOwner(self,*,oOwner:object) -> None:
        """
        Unregisters all notifications, where the notify function is a method of the given object (eg if a script / interface is unloaded)
        :param object oOwner: The object
        :return: Nothing
        """
        aHashes:List[int] = []
        for iHash, dEntry in self.dNotificationsHash.items():
            if getattr(dEntry['function'], '__self__', None) is oOwner:
                aHashes.append(iHash)
        for iHash in aHashes:
            self.UnRegisterNotification_ByHash(iHash=iHash)

    def SendNotification(self,*,uNotification:str, uDescription:str='', **kwargs) -> Dict:
        """
        Calls the function of all registered notifications for the notification name
        If valuelinks are given, the results of a call are passed to the next called function
        :param str uNotification: The notification
        :param str uDescription: A description text for the notification for debug purpposes
        :param kwargs: The args to be passed to the called function
        :return: A dict of function results
        """
        dRet:Dict = {}

        # Format for dValueLinks
        # [{"out":"name","in":"name"}]

        aNotificationFunctions:List = self.dNotifications.get(uNotification, []) + self.dNotifications.get('*', [])

        for dFunction in aNotificationFunctions:
            dArgs = copy(kwargs)
            aValueLinks=dFunction['valuelinks']
            if dRet is not None:
                for dValueLink in aValueLinks:
                    if dValueLink['in'] in dArgs and dValueLink['out'] in dRet:
                        dArgs[dValueLink['in']]=dRet[dValueLink['out']]

            Globals.oEvents.CopyActionPars(dTarget=dArgs, dSource=dFunction['args'], enReplaceOption=eReplaceOption.eDoNotReplaceTarget)
            if not dFunction['quiet']:
                if uDescription:
                    Logger.debug(f'Sending notification {uNotification} {uDescription} to {dArgs["notificationdescription"]}')
                else:
                    Logger.debug(f'Sending notification {uNotification} to {dArgs["notificationdescription"]}')
            Ret = dFunction['function'](**dArgs)
            if isinstance(Ret,dict):
                dRet = Ret
        return dRet
