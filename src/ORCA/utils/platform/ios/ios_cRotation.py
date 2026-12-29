# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from   kivy.logger           import Logger

try:
    # noinspection PyUnresolvedReferences
    from pyobjus import autoclassios
    # noinspection PyUnresolvedReferences
    from pyobjus.dylib_manager import load_framework
    Logger.debug('Sucessfully loaded autoclassios, load_framework')
except Exception as e1:
    Logger.error('Not able to load autoclassios' + str(e1))

from ORCA.Globals import Globals

class cRotation:
    """ Rotation Object for IOS untested    """
    def __init__(self):
        try:

            load_framework('/System/Library/Frameworks/UIKit.framework')
            UIDevice = autoclassios('UIDevice')
            self.UIDevice = UIDevice.alloc().init()

            NSSelectorFromString = autoclassios('NSSelectorFromString')
            self.NSString = NSSelectorFromString.alloc().init()
        except Exception as e:
            Logger.error('Orca is not supporting rotation on this IOS Version:'+str(e))

            '''
            if (self.interfaceOrientation != UIInterfaceOrientationPortrait) {
                // http://stackoverflow.com/questions/181780/is-there-a-documented-way-to-set-the-iphone-orientation
                // http://openradar.appspot.com/radar?id=697
                // [[UIDevice currentDevice] setOrientation:UIInterfaceOrientationPortrait]; // Using the following code to get around apple's static analysis
                [[UIDevice currentDevice] performSelector:NSSelectorFromString(@"setOrientation:") withObject:(id)UIInterfaceOrientationPortrait];
            '''

    def set_no_preference(self) -> None:
        """ untested / unfinished """
        pass
    def lock(self) -> None:
        """ untested / unfinished """
        if Globals.uDeviceOrientation=='landscape':
            self.set_landscape()
        else:
            self.set_portrait()

    def set_landscape(self) -> None:
        """ untested / unfinished """
        try:
            self.UIDevice.setOrientation(1)
        except Exception as e:
            Logger.error('Orca is not supporting rotation on this IOS Version:'+str(e))
    def set_portrait(self) -> None:
        """ untested / unfinished """
        try:
            self.UIDevice.setOrientation(2)
        except Exception as e:
            Logger.error('Orca is not supporting rotation on this IOS Version:'+str(e))

