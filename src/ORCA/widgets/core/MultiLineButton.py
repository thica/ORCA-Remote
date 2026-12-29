# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.button                    import Button
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs
__all__ = ['cMultiLineButton']

class cMultiLineButton(Button):
    """ base class for a multiline button """
    def __init__(self, **kw):
        super().__init__(**RemoveNoClassArgs(dInArgs=kw,oObject=Button))
        self.bind(size=self.setter('text_size'))
