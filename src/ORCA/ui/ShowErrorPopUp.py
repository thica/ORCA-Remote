# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import traceback
from ORCA.utils.LogError            import LogError
from ORCA.ui.RaiseQuestion          import cRaiseQuestion
from ORCA.utils.wait.StartWait      import StartWait
from ORCA.utils.wait.StopWait       import StopWait

from ORCA.Globals import Globals

__all__ = ['ShowErrorPopUp','ShowMessagePopUp']

class cShowErrorPopUp(cRaiseQuestion):
    """ Class to show an error popup """
    def ShowError(self,*,uTitle:str='',uMessage:str='',bAbort:bool=False,uTextContinue:str='',uTextQuit:str='',uStringDetails:str='') -> None:
        """Show an Error Message as Popup
        :param str uTitle: Title for Popup
        :param str uMessage: Message to Show
        :param bool bAbort: Terminates application after showing the popup (User decision)
        :param str uTextContinue: Caption for the continue button
        :param str uTextQuit: Caption for te Quit Button
        :param str uStringDetails: The details text
        Returns:     Nothing
        """

        StartWait()

        if bAbort:
            self.RaiseQuestion(uTitle=uTitle,uMessage=uMessage, fktYes=self.fktContinue,fktNo=self.fktErrorPopUpClose,uStringYes= uTextContinue,uStringNo = uTextQuit,uStringDetails=uStringDetails)
        else:
            self.RaiseQuestion(uTitle=uTitle,uMessage=uMessage, fktYes=self.fktContinue,uStringYes=uTextContinue,uStringDetails=uStringDetails)
        return

    # noinspection PyUnusedLocal,PyMethodMayBeStatic
    def fktErrorPopUpClose(self, *largs):
        """ Stops ORCA on user request """
        Globals.oApp.StopApp()

    # noinspection PyUnusedLocal,PyMethodMayBeStatic
    def fktContinue(self, *largs):
        """ Stops waiting and continues ORCA """
        StopWait()

def ShowErrorPopUp(*,uTitle:str='$lvar(5017)',uMessage:str='',bAbort:bool=False,uTextContinue:str='$lvar(5000)',uTextQuit:str='$lvar(5005)',uStringDetails:str='', oException=None) -> cShowErrorPopUp:
    """ Convenience function """
    oShowErrorPopUp:cShowErrorPopUp = cShowErrorPopUp()
    uTrace   = traceback.format_exc()
    uMsg:str = uMessage

    if uStringDetails!='':
        uMsg = uMessage + '\n' + uStringDetails
    else:
        uMsg = uMsg + '\n' + uTrace

    LogError(uMsg=uMsg,oException=oException)

    if uStringDetails=='':
        uStringDetails = uTrace

    Globals.oSound.PlaySound(SoundName=Globals.oSound.eSounds.error)
    oShowErrorPopUp.ShowError(uTitle=uTitle, uMessage=uMessage, bAbort=bAbort, uTextContinue=uTextContinue, uTextQuit=uTextQuit,uStringDetails=uStringDetails)
    return oShowErrorPopUp

def ShowMessagePopUp(*,uTitle:str='$lvar(5010)',uMessage:str='',uTextContinue:str='$lvar(5000)',uTextQuit:str='$lvar(5005)') -> cShowErrorPopUp:
    """ Convinience function """
    oShowErrorPopUp:cShowErrorPopUp = cShowErrorPopUp()
    Globals.oSound.PlaySound(SoundName=Globals.oSound.eSounds.message)
    oShowErrorPopUp.ShowError(uTitle=uTitle, uMessage=uMessage, bAbort=False, uTextContinue=uTextContinue, uTextQuit=uTextQuit)
    return oShowErrorPopUp