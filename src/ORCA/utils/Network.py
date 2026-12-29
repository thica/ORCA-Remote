# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import threading

from kivy.clock                     import Clock
from kivy.logger                    import Logger
from kivy.event                     import EventDispatcher
from pyasn1.type.univ import Boolean

from ORCA.utils.Sleep               import fSleep
from ORCA.ui.RaiseQuestion          import ShowQuestionPopUp
from ORCA.utils.platform            import OS_SystemIsOnline, OS_Ping
from ORCA.utils.wait.StartWait      import StartWait
from ORCA.utils.wait.StopWait       import StopWait
from ORCA.vars.Access               import ExistLVar

from ORCA.Globals import Globals

__all__ = ['cWaitForConnectivity','Ping','NormalizeMac','IsOnlineDirect','IsIPV6']

def Ping(*,uHostname:str) ->bool:
    """ Ping function """
    return OS_Ping(uHostname)


def IsOnlineDirect()->bool:
    """ checks, if the device is connected to the network """
    if not Globals.bConfigCheckForNetwork:
        Logger.debug('Skipping wait for connecivity')
        return True
    elif Globals.uNetworkCheckType=='ping':
        Logger.debug('Checking for network connectivity (ping)')
        uPingAddress:str=Globals.uConfigCheckNetWorkAddress
        if uPingAddress=='auto':
            uPingAddress=Globals.uIPGateWayV4
        Logger.debug(f'Pinging {uPingAddress}')
        return Ping(uHostname=uPingAddress)
    elif Globals.uNetworkCheckType=='system':
        return OS_SystemIsOnline()
    else:
        return True


# noinspection PyUnusedLocal
def IsOnline(*largs):
    """ checks, if the device is connected to the network """
    Globals.oWaitForConnectivity.bIsOnline = IsOnlineDirect()
    Clock.schedule_once(Globals.oWaitForConnectivity.on_onlinestatechecked, 0)
    #self.dispatch('on_onlinestatechecked')

class cWaitForConnectivity(EventDispatcher):
    """ Waits, if device is connected to the network """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bCancel:bool         = False
        self.bIsWaiting:bool      = False
        self.bIsOnline:bool       = False
        self.oPopup               = None
        self.oThread              = None
        self.bNoGui:bool          = False
        # noinspection PyUnresolvedReferences
        self.register_event_type('on_waitforconnectivity_finished')

    # noinspection PyUnusedLocal
    def IsOnline(self, *largs)-> None:
        """ sub function to test, if online """

        if not Globals.bConfigCheckForNetwork:
            Logger.debug('Skipping wait for connecivity')
            self.bIsOnline = True
        elif Globals.uNetworkCheckType=='ping':
            Logger.debug('Checking for network connectivity (ping)')
            Logger.debug('Pinging '+Globals.uConfigCheckNetWorkAddress)
            self.bIsOnline = Ping(uHostname=Globals.uConfigCheckNetWorkAddress)
        elif Globals.uNetworkCheckType=='system':
            self.bIsOnline=OS_SystemIsOnline()
        else:
            self.bIsOnline = True
        # noinspection PyUnresolvedReferences
        self.dispatch('on_onlinestatechecked')

    # noinspection PyUnusedLocal
    def on_onlinestatechecked(self, *largs)-> None:
        """ called, when the tsated has been checked """
        Logger.debug('Checking for network connectivity online state checked')
        if not self.bIsWaiting:
            return
        if not self.bIsOnline:
            Clock.schedule_once(self.StartNextThread, 0)
            fSleep(fSeconds=0.6)
            return
        self.StopWait()

    # noinspection PyUnusedLocal
    def StartNextThread(self,*largs)-> None:
        """ Starts the next thread to check, if online """
        #Logger.debug('Checking for network connectivity start thread')
        #fSleep(0.01)
        #Clock.schedule_once(IsOnline, 0)
        #return

        if self.oThread is not None:
            self.oThread.join()

        self.oThread = threading.Thread(target=IsOnline, name='WaitNetworkThread', daemon=True)
        self.oThread.start()

    def Wait(self, bNoGui:bool=False)-> bool:
        """ Main entry point to wait """
        Logger.debug('Checking for network connectivity')
        self.bIsWaiting    = True
        self.bCancel       = False
        self.bNoGui        = bNoGui
        StartWait()
        self.bIsOnline     = False

        bLangLoaded = ExistLVar('5012')
        if bLangLoaded:
            uMessage    = '$lvar(5012)'
        else:
            uMessage    = 'Waiting for network connectivity'

        if not self.bNoGui:
            self.oPopup=ShowQuestionPopUp(uTitle='$lvar(5010)',uMessage= uMessage,fktYes=self.CancelWaitForConnectivity,uStringYes='$lvar(5009)',uSound= 'message')
        Clock.schedule_once(self.StartNextThread, 0)
        return False

    def StopWait(self)-> None:
        """ Main entry point to stop waiting """
        if self.oPopup:
            self.oPopup.ClosePopup()
        self.CancelWaitForConnectivity()

    # noinspection PyUnusedLocal
    def CancelWaitForConnectivity(self, *largs)-> None:
        """ Called, when the user pushes the cancel button """
        if self.oThread is not None:
            self.oThread.join()
        self.bCancel    = True
        self.bIsWaiting = False
        self.oPopup     = None
        StopWait()
        self.bIsWaiting = False
        # noinspection PyUnresolvedReferences
        self.dispatch('on_waitforconnectivity_finished')

    def on_waitforconnectivity_finished(self)-> None:
        """  Dummy for the event dispatcher """
        pass


def NormalizeMac(uMacAddress:str) -> str:
    # Check macaddress format and try to compensate
    uRet:str = uMacAddress
    if len(uRet) == 12:
        pass
    elif len(uRet) == 12 + 5:
        sep = uRet[2]
        uRet = uRet.replace(sep, '')
    else:
        Logger.error("Wrong format for MAC Address:"+uMacAddress)
    return uRet

def IsIPV6(uIP:str) -> bool:
    # a little bit hacky, but should work
    return uIP.find('.') == -1
