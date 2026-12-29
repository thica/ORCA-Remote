# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

import os

# sounds: kivy uses the first provider of the list which loads
# android: the Android MediaPlayer (via jnius); sdl2 deadlocks on Android while ffpyplayer plays a video (with audio)
# sdl2: all other platforms (android fails to load there, as jnius is missing): decoded on load, played without the GIL
# without this kivy picks ffpyplayer for sounds, which gives no output on Android
os.environ['KIVY_AUDIO'] = 'android,sdl2'
os.environ['KIVY_VIDEO'] = 'ffpyplayer'

import traceback
from kivy.logger    import Logger
from ORCA.App       import ORCA_App
uMsg:str=""
ORCA = None
try:

    ORCA = ORCA_App()
    if __name__ in ('__android__', '__main__'):
        ORCA.run()
except Exception as exception:
    uMsg = 'ORCA:Unexpected error:'+ str(exception)
    Logger.critical(uMsg)
    uMsg= uMsg+ '\n'+traceback.format_exc()
    Logger.critical(uMsg)
    #fallback to create an erro message
    import kivy
    from kivy.app import App
    from kivy.uix.label import Label
    class MyApp(App):

        def build(self):
            global uMsg
            return Label(text=uMsg)

    MyApp().run()
    if ORCA is not None:
        ORCA.StopApp()
        pass




