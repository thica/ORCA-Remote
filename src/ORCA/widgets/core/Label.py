# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                             import Tuple
from kivy.uix.label                     import Label
from kivy.graphics                      import Color
from kivy.graphics                      import Rectangle
from kivy.properties                    import ListProperty

from ORCA.widgets.core.ButtonBehaviour  import cOrcaButtonBehaviour
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs
__all__ = ['cLabel']


# noinspection PyUnusedLocal
class cLabel(cOrcaButtonBehaviour,Label):
    """ base class for a label """

    # noinspection PyArgumentList
    background_color = ListProperty([0, 0, 0, 0])

    def __init__(self, **kwargs):

        Label.__init__(self,**RemoveNoClassArgs(dInArgs=kwargs,oObject=Label))
        cOrcaButtonBehaviour.__init__(self,**kwargs)

        if 'background_color' in kwargs:
            self.background_color=kwargs['background_color']

        if not self.background_color==[0, 0, 0, 0]:
            with self.canvas.before:
                Color(self.background_color[0],self.background_color[1], self.background_color[2],self.background_color[3])
                self.rect_bg = Rectangle(size=self.size,pos=self.pos)
            self.bind(pos=self.update_graphics_pos,size=self.update_graphics_size)

    def update_graphics_pos(self, instance, value:Tuple) -> None:
        """ Update the label after position change """
        self.rect_bg.pos = value

    def update_graphics_size(self, instance, value:Tuple)  -> None:
        """ Update the label after size change """
        self.rect_bg.size = value

    def on_touch_up(self, touch) -> bool:
        """ handles the touch event """
        if cOrcaButtonBehaviour.on_touch_up(self,touch):
            Label.on_touch_up(self,touch)
            return True
        else:
            return Label.on_touch_up(self,touch)
