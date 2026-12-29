# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                             import Tuple
from typing                             import List
from kivy.uix.widget                    import Widget
from kivy.graphics                      import Color
from kivy.graphics                      import Rectangle
from kivy.properties                    import ListProperty
from ORCA.widgets.core.ButtonBehaviour  import cOrcaButtonBehaviour
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs

__all__ = ['cTouchRectangle']

class cTouchRectangle(cOrcaButtonBehaviour,Widget):

    # noinspection PyArgumentList
    background_color = ListProperty([0.0, 0.0, 0.0, 0.0])

    def __init__(self,**kwargs):

        self.aBackGroundColor:List=[]

        cOrcaButtonBehaviour.__init__(self,**kwargs)
        Widget.__init__(self,**RemoveNoClassArgs(dInArgs=kwargs,oObject=Widget))

        if 'background_color' in kwargs:
            self.background_color=kwargs['background_color']

        # create the graphics
        with self.canvas:
            Color(self.background_color [0],self.background_color [1], self.background_color [2],self.background_color [3])
            self.rect_bg = Rectangle( pos=self.pos, size=self.size)
        self.bind(pos=self.update_graphics_pos,size=self.update_graphics_size)

    # noinspection PyUnusedLocal
    def update_graphics_pos(self, instance:Widget, value:Tuple) -> None:
        self.rect_bg.pos = value

    # noinspection PyUnusedLocal
    def update_graphics_size(self, instance:Widget, value:Tuple) -> None:
        self.rect_bg.size = value

    def SetColor(self,aBackGroundColor:List[float]) -> None:
        self.aBackGroundColor=aBackGroundColor
        self.canvas.clear()
        with self.canvas:
            Color(self.aBackGroundColor[0],self.aBackGroundColor[1], self.aBackGroundColor[2],self.aBackGroundColor[3])
            self.rect_bg = Rectangle( pos=self.pos, size=self.size)

