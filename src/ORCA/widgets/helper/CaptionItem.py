# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2027-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                            import Union

__all__ = ['cCaptionItem']

class cCaptionItem:
    """
    The data of a single caption of a widget (a widget can have several captions, only one is shown).
    The caption is either a text or an icon, and has a single font size.
    Showing a caption does not change the original caption
    """
    def __init__(self,*,uOrgCaption:str,fTextFontSize:float,fIconFontSize:float) -> None:
        self.uOrgCaption:str            = uOrgCaption       # as defined, vars are not replaced
        self.fTextFontSize:float        = fTextFontSize     # size to use, if the caption is a text
        self.fIconFontSize:float        = fIconFontSize     # size to use, if the caption is an icon
        self.bIsIcon:Union[bool,None]   = None              # None: not known by now (eg the var is still empty)
        self.fFontSize:float            = fTextFontSize
        self.bHasOwnFontSize:bool       = False             # True, if the size is given for this caption only

    def SetFontSize(self,*,fFontSize:float) -> None:
        """ Sets the font size for this caption only, regardless if it is a text or an icon """
        self.fTextFontSize   = fFontSize
        self.fIconFontSize   = fFontSize
        self.fFontSize       = fFontSize
        self.bHasOwnFontSize = True

    def IsBound(self) -> bool:
        """ Returns True, if the caption is bound to a var (or contains the list of a dropdown). It is not replaced by a fixed caption """
        return '$var(' in self.uOrgCaption or '$lvar(' in self.uOrgCaption or ':::' in self.uOrgCaption

    def SetOrgCaption(self,*,uCaption:str) -> None:
        """ Sets a new original caption, a bound caption is kept """
        if not self.IsBound():
            self.uOrgCaption = uCaption

    def SetType(self,*,bIsIcon:bool) -> bool:
        """
        Sets the type of the caption and the font size, which belongs to the type
        :return: False, if the type was already known and has been changed
        """
        bRet:bool = self.bIsIcon is None or self.bIsIcon == bIsIcon
        self.bIsIcon = bIsIcon
        if bIsIcon:
            self.fFontSize = self.fIconFontSize
        else:
            self.fFontSize = self.fTextFontSize
        return bRet
