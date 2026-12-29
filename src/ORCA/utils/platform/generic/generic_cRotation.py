# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import kivy.core.window
from ORCA.Globals import Globals

class cRotation:
    """ Rotation object for Windows based OS"""
    def __init__(self):
        self.bLocked=False
    def set_landscape(self) -> None:
        """ sets landscape (changes x/y values) """
        if Globals.iAppWidth<Globals.iAppHeight:
            self.DoRotate()
    def DoRotate(self) -> None:
        """ rotates to the required rotation """
        if not self.bLocked:
            Globals.iAppWidth,Globals.iAppHeight = Globals.iAppHeight, Globals.iAppWidth,
            kivy.core.window.Window.size=(Globals.iAppWidth,Globals.iAppHeight)
            for oDef in Globals.oDefinitions:
                oDef.fRationX,oDef.fRationY = oDef.fRationY,oDef.fRationX
    def set_portrait(self) -> None:
        """ sets portrait (changes x/y values) """
        if Globals.iAppWidth>Globals.iAppHeight:
            self.DoRotate()
    def lock(self) -> None:
        """ dummy """
        self.bLocked=True
