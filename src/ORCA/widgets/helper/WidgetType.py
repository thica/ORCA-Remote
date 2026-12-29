# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                            import Dict
from enum                              import Enum
from enum                              import auto

__all__ = ['eWidgetType','dWidgetTypeToId']

class eWidgetType(Enum):
    """
    Helper Class to enumerate through widget names
    """
    ERROR           = auto()
    NoWidget        = auto()
    BackGround      = auto()
    TextField       = auto()
    Button          = auto()
    Picture         = auto()
    Anchor          = auto()
    TextInput       = auto()
    Knob            = auto()
    FileViewer      = auto()
    Slider          = auto()
    Rectangle       = auto()
    Circle          = auto()
    Video           = auto()
    DropDown        = auto()
    ColorPicker     = auto()
    Settings        = auto()
    Switch          = auto()
    SkipWidget      = auto()
    FileBrowser     = auto()
    ScrollList      = auto()
    ScrollContainer = auto()
    Border          = auto()

    def __str__(self):
        return str(self.value)

dWidgetTypeToId:Dict[str,eWidgetType] = {}
for uName, eValue in eWidgetType.__members__.items():
    dWidgetTypeToId[uName.upper()] = eValue

