# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2027-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                            import Dict
from typing                            import List
from typing                            import Union

__all__ = ['cCaptionItem']

class cCaptionItem:
    """
    A single caption of a widget with all its text attributes (a widget can have several captions, only one is shown).
    The caption is either a text or an icon.
    Showing a caption does not change the original caption
    """
    def __init__(self) -> None:
        # the definition
        self.uOrgCaption:str            = ''                # as defined, vars are not replaced
        self.uOrgFontIndex:str          = 'Sans'            # font to use, if the caption is a text
        self.aOrgTextColor:List[float]  = [1.0,1.0,1.0,1.0] # color to use, if the icon does not have its own color
        self.fTextFontSize:float        = 30                # size to use, if the caption is a text
        self.fIconFontSize:float        = 50                # size to use, if the caption is an icon
        self.bHasOwnFontSize:bool       = False             # True, if the font size is given for this caption only
        self.bBold:bool                 = False
        self.bItalic:bool               = False
        self.bShorten:bool              = False
        self.iLines:int                 = 0
        self.uhTextAlign:str            = 'center'
        self.uvTextAlign:str            = 'top'
        # the state, will be set when the caption is prepared to be shown
        self.uCaption:str               = ''                # vars are replaced, an icon is converted to its character
        self.uFontIndex:str             = self.uOrgFontIndex
        self.aTextColor:List[float]     = self.aOrgTextColor
        self.bIcon:bool                 = False             # True, if an icon is shown
        self.fScale:float               = 1.0               # scale of the icon
        self.bIsIcon:Union[bool,None]   = None              # type of the caption, None: not known by now (eg the var is still empty)
        self.bIgnoreIconColor:bool      = False             # True, if the color has been set by an action

    def IsBound(self) -> bool:
        """ Returns True, if the caption is bound to a var (or contains the list of a dropdown). It is not replaced by a fixed caption """
        return '$var(' in self.uOrgCaption or '$lvar(' in self.uOrgCaption or ':::' in self.uOrgCaption

    def SetOrgCaption(self,*,uCaption:str) -> None:
        """ Sets a new original caption, a bound caption is kept """
        if not self.IsBound():
            self.uOrgCaption = uCaption

    def ResetState(self,*,uCaption:str) -> None:
        """ Starts with a new caption to show (vars are replaced), and the attributes as defined """
        self.uCaption   = uCaption
        self.uFontIndex = self.uOrgFontIndex
        self.aTextColor = self.aOrgTextColor
        self.bIcon      = False

    def SetType(self,*,bIsIcon:bool) -> bool:
        """
        Sets the type of the caption
        :return: False, if the type was already known and has been changed
        """
        bRet:bool = self.bIsIcon is None or self.bIsIcon == bIsIcon
        self.bIsIcon = bIsIcon
        return bRet

    def SetTextColor(self,*,aTextColor:List[float]) -> None:
        """ Sets a new color, it replaces the color of an icon as well """
        self.aOrgTextColor    = aTextColor
        self.aTextColor       = aTextColor
        self.bIgnoreIconColor = True

    def GetFontSize(self) -> float:
        """ Returns the font size, which belongs to the type of the caption """
        fFontSize:float = self.fTextFontSize
        if self.bIsIcon:
            fFontSize = self.fIconFontSize
        if self.bIcon:
            fFontSize = int(fFontSize * self.fScale)
        return fFontSize

    def GetTextArgs(self) -> Dict:
        """ Returns the attributes for the kivy object, except the font size """
        return {'halign'    : self.uhTextAlign,
                'valign'    : self.uvTextAlign,
                'italic'    : self.bItalic,
                'bold'      : self.bBold,
                'max_lines' : self.iLines,
                'shorten'   : self.bShorten,
                'color'     : self.aTextColor,
                'font_name' : self.uFontIndex,
                'text'      : self.uCaption}
