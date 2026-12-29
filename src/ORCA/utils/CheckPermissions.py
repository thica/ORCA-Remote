# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.clock                     import Clock
from kivy.logger                    import Logger
from kivy.event                     import EventDispatcher

from ORCA.ui.RaiseQuestion          import ShowQuestionPopUp
from ORCA.utils.platform            import OS_CheckPermissions
from ORCA.utils.platform            import OS_RequestPermissions
from ORCA.utils.wait.StartWait      import StartWait
from ORCA.utils.wait.StopWait       import StopWait
from ORCA.vars.Access               import ExistLVar

from ORCA.Globals import Globals

__all__ = ['cCheckPermissions']


class cCheckPermissions(EventDispatcher):
    """ Waits, until we have the permissions """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.bCancel: bool         = False
        self.bIsWaiting: bool      = False
        self.bHasPermissions: bool = False
        self.oPopup                = None
        self.oCheckEvent           = None
        # noinspection PyUnresolvedReferences
        self.register_event_type('on_checkpermissions_finished')

    # noinspection PyUnusedLocal
    def on_permissionschecked(self, *largs):
        """ called, when the state has been checked """
        # Logger.debug('Checking permissions')
        if not self.bIsWaiting:
            return
        if not self.bHasPermissions:
            self.oCheckEvent = Clock.schedule_once(self.CheckPermissionsState, 0.6)
            return
        self.StopWait()

    # noinspection PyUnusedLocal
    def CheckPermissionsState(self, *largs):
        """ Checks, if we have permissions """
        self.bHasPermissions = OS_CheckPermissions()
        self.on_permissionschecked()

    def Wait(self):
        """ Main entry point to wait """

        Logger.debug(f'Checking for permissions  In: {Globals.oPathUserDownload}')

        self.bCancel       = False
        self.bHasPermissions = OS_CheckPermissions()
        if self.bHasPermissions:
            Globals.bHasPermissions=True
            return True

        self.bIsWaiting    = True
        StartWait()

        uTitle: str
        uMessage: str
        uGrant: str
        uQuit: str
        bLangLoaded: bool = ExistLVar('5042')
        if bLangLoaded:
            uTitle      = '$lvar(5010)'
            uMessage    = '$lvar(5042)'
            uGrant      = '$lvar(5043)'
            uQuit       = '$lvar(5005)'
        else:
            uTitle      = 'Message'
            uMessage    = 'ORCA requires write access, please grant'
            uGrant      = 'Grant Access'
            uQuit       = 'Quit ORCA!'

        self.oPopup=ShowQuestionPopUp(uTitle=uTitle,uMessage= uMessage,fktYes=self.GrantAccess,fktNo=self.StopApp,uStringYes=uGrant,uStringNo=uQuit,uSound= 'message')
        self.oCheckEvent = Clock.schedule_once(self.CheckPermissionsState, 0)
        return False

    def StopWait(self):
        """ Main entry point to stop waiting """
        if self.oPopup:
            self.oPopup.ClosePopup()

        Globals.bHasPermissions = self.bHasPermissions
        self.CancelCheckPermissions()

    # noinspection PyUnusedLocal
    def CancelCheckPermissions(self, *largs):
        """ Called, when the user pushes the cancel button """
        if self.oCheckEvent is not None:
            self.oCheckEvent.cancel()
            self.oCheckEvent = None
        self.bCancel    = True
        self.bIsWaiting = False
        self.oPopup     = None
        StopWait()
        # noinspection PyUnresolvedReferences
        self.dispatch('on_checkpermissions_finished')

    # noinspection PyMethodMayBeStatic,PyUnusedLocal
    def StopApp(self, *largs):
        Globals.oApp.StopApp()

    # noinspection PyUnusedLocal
    def GrantAccess(self, *largs):
        """ Called, when the user pushes the grant access button """
        self.StopWait()
        self.Wait()
        OS_RequestPermissions()
        return

    def on_checkpermissions_finished(self):
        """  Dummy for the event dispatcher """
        pass
