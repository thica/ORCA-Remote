# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.image                     import Image
from ORCA.widgets.core.ButtonBehaviour  import cOrcaButtonBehaviour
from ORCA.utils.RemoveNoClassArgs          import RemoveNoClassArgs

__all__ = ['cTouchImage']

class cTouchImage(cOrcaButtonBehaviour,Image):
    def __init__(self,**kwargs):
        Image.__init__(self,**RemoveNoClassArgs(dInArgs=kwargs,oObject=Image))
        cOrcaButtonBehaviour.__init__(self,**kwargs)
