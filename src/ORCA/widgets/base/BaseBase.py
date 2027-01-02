# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING
from typing                             import Union
from typing                             import Callable
from typing                             import Any
import uuid
from xml.etree.ElementTree              import Element
from kivy.uix.widget                    import Widget
from ORCA.widgets.core.Border           import cBorder
from ORCA.widgets.helper.WidgetType     import eWidgetType

if TYPE_CHECKING:
    from ORCA.definition.Definition import cDefinition
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetBaseBase']


# noinspection PyMethodMayBeStatic,PyUnusedLocal
class cWidgetBaseBase:
    def __init__(self,**kwargs):

        self.bIsEnabled:bool                           = True
        self.bIsCreated:bool                           = False
        self.eWidgetType:eWidgetType                   = eWidgetType.NoWidget
        self.fOrgOpacity:float                         = 1.0
        self.fRationX:float                            = 1.0
        self.fRationY:float                            = 1.0
        self.fScale:float                              = 1.0
        self.iAnchorHeight:int                         = 0
        self.iAnchorPosX:int                           = 0
        self.iAnchorPosY:int                           = 0
        self.iAnchorWidth:int                          = 0
        self.iGapX:int                                 = 0
        self.iGapY:int                                 = 0
        self.iHeight:int                               = 10
        self.iHeightInit:int                           = 10
        self.iPosX:int                                 = 0
        self.iPosXInit:int                             = 0
        self.iPosY:int                                 = 0
        self.iPosYInit:int                             = 0
        self.iWidth:int                                = 10
        self.iWidthInit:int                            = 10
        self.oBorder:Union[cBorder,None]               = None
        self.oDef:Union[cDefinition,None]              = None
        self.oObject:Union[Widget,None]                = None         # oObject is the kivy Widget
        self.oParent:Union[Widget,None]                = None
        self.oParentScreenPage:Union[cScreenPage,None] = None
        self.uAnchorName: str                          = ''
        self.uConfigName:str                           = ''  # as we can use most widgets as Anchors, we need to have interface and config generic
        self.uFileName:str                             = ''
        self.uFileNames:str                            = ''
        self.uID                                       = str(uuid.uuid4())
        self.uInterFace:str                            = ''  # as we can use most widgets as Anchors, we need to have interface and config generic
        self.uLastWidgetID                             = ''
        self.uName:str                                 = 'noname'

    def ParseXMLBaseNode (self,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        # dummy
        return True
    def CreateBase(self,Parent:Widget,Class:Union[Callable,str]) -> bool:
        # dummy
        return True
    def SetCaption(self,uCaption:str) -> bool:
        # dummy
        return True
    def ShowCaption(self,*,iIndex:int) -> bool:
        # dummy
        return True
    def UpdateWidget(self) -> bool:
        # dummy
        return True
    def UpdateWidgetSecondCaption(self) -> bool:
        # dummy
        return True
    def SetWidgetFontStyle(self,bBold:Union[bool,None],bItalic:Union[bool,None],uColor:Union[str,None]) -> bool:
        # dummy
        return True
    def GetWidgetFontStyle(self,uType:str) -> str:
        # dummy
        return ''
    def GetCaption(self) -> str:
        # dummy
        return ''
    def AddArg(self,uKey:str,oValue:Any) -> None:
        # dummy
        return

