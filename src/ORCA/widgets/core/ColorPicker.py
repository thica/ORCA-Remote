# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Callable
from kivy.uix.colorpicker           import ColorPicker
from ORCA.utils.RemoveNoClassArgs   import RemoveNoClassArgs

__all__ = ['cColorPicker']

class cColorPicker(ColorPicker):
    """ Core Widget for a colorpicker """
    def __init__(self,**kwargs):

        super().__init__(**RemoveNoClassArgs(dInArgs=kwargs,oObject=ColorPicker))
        self.register_event_type('on_colorset')
        self.cFktTouchUp:Callable = self.wheel.on_touch_up
        self.wheel.on_touch_up=self.On_TouchUpColorWheel

    def On_TouchUpColorWheel(self,touch) -> None:
        """ action will be scheduled on a colorpicker click """
        self.cFktTouchUp(touch)
        self.dispatch('on_colorset')

    def on_colorset(self,**kwargs) -> None:
        """ dummy """
        pass

    '''
    self.hex_color trigger setzen
    '''

