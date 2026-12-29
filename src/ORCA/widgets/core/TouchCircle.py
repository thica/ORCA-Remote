# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                             import List
from typing                             import Tuple
from kivy.uix.widget                    import Widget
from kivy.graphics                      import Color
from kivy.graphics                      import Ellipse
from ORCA.widgets.core.ButtonBehaviour  import cOrcaButtonBehaviour
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs

__all__ = ['cTouchCircle']

class cTouchCircle(cOrcaButtonBehaviour,Widget):
    def __init__(self,**kwargs):
        self.aBackGroundColor:List[float] = kwargs['background_color']
        Widget.__init__(self,**RemoveNoClassArgs(dInArgs=kwargs,oObject=Widget))
        cOrcaButtonBehaviour.__init__(self,**kwargs)
        # create the graphics
        with self.canvas:
            Color(self.aBackGroundColor[0],self.aBackGroundColor[1], self.aBackGroundColor[2],self.aBackGroundColor[3])
            self.rect_bg = Ellipse( pos=self.pos, size=self.size, angle_end=kwargs['angle_end'], angle_start=kwargs['angle_start'], source=kwargs['source'])

        self.bind(pos=self.update_graphics_pos,size=self.update_graphics_size)

    # noinspection PyUnusedLocal
    def update_graphics_pos(self, instance:Widget, value:Tuple) -> None:
        self.rect_bg.pos = value

    # noinspection PyUnusedLocal
    def update_graphics_size(self, instance:Widget, value:Tuple) -> None:
        self.rect_bg.size = value

    def SetColor(self,aBackGroundColor:List[float]) -> None:
        self.aBackGroundColor=aBackGroundColor
        with self.canvas:
            self.canvas.clear()
            Color(self.aBackGroundColor[0],self.aBackGroundColor[1], self.aBackGroundColor[2],self.aBackGroundColor[3])
            self.rect_bg = Ellipse( pos=self.pos, size=self.size)
    def ModifyAngle(self,**kwargs) -> None:
        with self.canvas:
            self.canvas.clear()
            Color(self.aBackGroundColor[0],self.aBackGroundColor[1], self.aBackGroundColor[2],self.aBackGroundColor[3])
            self.rect_bg = Ellipse( pos=self.pos, size=self.size, angle_end=kwargs['angle_end'], angle_start=kwargs['angle_start'], source=kwargs['source'])


