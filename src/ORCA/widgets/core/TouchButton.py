# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.button                    import Button
from ORCA.widgets.core.ButtonBehaviour  import cOrcaButtonBehaviour
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs

class cTouchButton(cOrcaButtonBehaviour,Button):
    def __init__(self,**kwargs):
        Button.__init__(self,**RemoveNoClassArgs(dInArgs=kwargs,oObject=Button))
        cOrcaButtonBehaviour.__init__(self,**kwargs)

    def on_touch_down(self, touch) -> bool:
        if cOrcaButtonBehaviour.on_touch_down(self,touch):
            Button.on_touch_down(self,touch)
            return True
        else:
            return False

    def on_touch_up(self, touch) -> bool:
        if cOrcaButtonBehaviour.on_touch_up(self,touch):
            Button.on_touch_up(self,touch)
            return True
        else:
            return Button.on_touch_up(self,touch)
