# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                           import Logger
from ORCA.Globals import Globals

try:
    # noinspection PyUnresolvedReferences
    from plyer import orientation
    Logger.info('plyer/orientation available')
except Exception as e:
    Logger.info('plyer/orientation not available')


# noinspection PyMethodMayBeStatic
class cRotation:
    """
    Rotation object for Android
    CTH: Reworked to use plyer
    """

    def __init__(self):
        pass

    def lock(self) -> None:
        """ Locks to the current screen orientation. """
        Logger.debug('Android Locking orienation to '+Globals.uDeviceOrientation)

        if Globals.uDeviceOrientation=='landscape':
            orientation.set_landscape()
        else:
            orientation.set_portrait()


    def set_landscape(self) -> None:
        """
        Asks the activity to take a landscape orientation.
        """

        orientation.set_landscape()

    def set_portrait(self) -> None:
        """
        Asks the activity to take a portrait orientation.
        """

        orientation.set_portrait()

