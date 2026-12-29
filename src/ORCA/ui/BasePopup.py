# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations
from typing import List
from typing import Union
from kivy.uix.widget import Widget
from kivy.uix.popup import Popup


__all__ = ['SettingSpacer', 'cBasePopup', 'IsPopupActive', 'CloseActivePopup']


class SettingSpacer(Widget):
    """ Internal class, not documented. """
    pass


class cBasePopup:
    """  Base class for Application Popups """

    aPopUps:List[cBasePopup] = []

    def __init__(self):
        cBasePopup.aPopUps.append(self)
        self.oPopup:Union[Popup,None]   = None
        self.bPreventCloseOnEscKey:bool = False

    def ClosePopup(self) -> None:
        """ closes the popup """
        if self.oPopup:
            # don't use animation, as this conflicts with scheduled init
            self.oPopup.dismiss(animation=False)
        self.oPopup = None
        if self in cBasePopup.aPopUps:
            cBasePopup.aPopUps.remove(self)


def IsPopupActive() -> bool:
    """ checks, if we already show a popup """
    return not len(cBasePopup.aPopUps) == 0


def CloseActivePopup(*,oPopUp:Union[Popup,None]=None, bTriggeredByESCKey:bool=False) -> None:
    """ closes the latest popup """
    if oPopUp is None:
        if not len(cBasePopup.aPopUps) == 0:
            oPopUp = cBasePopup.aPopUps[-1]
            if bTriggeredByESCKey and oPopUp.bPreventCloseOnEscKey:
                return
            oPopUp.ClosePopup()
    else:
        if bTriggeredByESCKey and oPopUp.bPreventCloseOnEscKey:
            return
        oPopUp.ClosePopup()
