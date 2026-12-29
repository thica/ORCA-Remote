# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.widgets.GeoClass              import cWidgetGeoClass
from ORCA.widgets.core.TouchRectangle   import cTouchRectangle

__all__ = ['cWidgetRectangle']

class cWidgetRectangle(cWidgetGeoClass):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-RECTANGLE
    WikiDoc:TOCTitle:Rectangle
    = RECTANGLE =
    The rectangle widget creates a colored rectangle. You could add click/double click and wipe actions as well.
    There are only a few attributes for the rectangle widget.

    The following attributes are additional attributes to common widget attributes
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "RECTANGLE". Capital letters!
    |-
    |backgroundcolor
    |The background color of the rectangle in hexadecimal RGBA format. It has to start with a pound sign (eg: #ff00ffff). Please use only low capital chars.
    |}</div>

    Below you see an example for a rectangle
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name="Rectangle 1" type="RECTANGLE" posx="%70" posy="%10" width="%8" height="of:width:self:*1.2"  backgroundcolor='#00FF0040' />
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.oGeoClass=cTouchRectangle
