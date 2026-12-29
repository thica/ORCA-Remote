# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__             import annotations
from typing                 import TYPE_CHECKING
from kivy.logger            import Logger
from ORCA.utils.platform    import OS_GetRotationObject

if TYPE_CHECKING:
    from ORCA.utils.platform.generic.generic_cRotation import cRotation

__all__ = ['cRotationLayer']

class cRotationLayer:
    """ Rotation abstraction layer """
    def __init__(self):
        Logger.debug ('Loading Orientation Support' )
        self.bLocked:bool = False
        self.oRotation:cRotation = OS_GetRotationObject()
    def Lock(self):
        """ Locks the rotation on a device """
        Logger.debug ('Orientation Lock' )
        if self.oRotation:
            self.oRotation.lock()
        self.bLocked = True
    def SetOrientation_Landscape(self):
        """rotate a device to landscape """
        Logger.debug ('SetOrientation_Landscape' )
        if self.oRotation:
            self.oRotation.set_landscape()
    def SetOrientation_Portrait(self):
        """rotate a device to portrait """
        Logger.debug ('SetOrientation_Portrait' )
        if self.oRotation:
            self.oRotation.set_portrait()

