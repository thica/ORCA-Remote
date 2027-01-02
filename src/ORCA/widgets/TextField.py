# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                     import annotations
from typing                         import TYPE_CHECKING

from xml.etree.ElementTree          import Element
from kivy.uix.widget                import Widget
from ORCA.widgets.base.Base         import cWidgetBase
from ORCA.widgets.base.BaseBase     import cWidgetBaseBase
from ORCA.widgets.base.BaseText     import cWidgetBaseText
from ORCA.widgets.base.BaseAction   import cWidgetBaseAction

from ORCA.widgets.core.Label        import cLabel
from ORCA.utils.XML                 import GetXMLBoolAttribute
if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetTextField']

class cWidgetTextField(cWidgetBase,cWidgetBaseText,cWidgetBaseAction,cWidgetBaseBase):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-TEXTFIELD
    WikiDoc:TOCTitle:TextField
    = TEXTFIELD =

    The textfield widget enable you to place a text on a page
    There are different attributes to control text rendering. Please note: Text attributes are shared with other widgets like buttons as well.
    The following attributes are additional attributes to common widget attributs

    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "TEXTFIELD". Capital letters!
    |-
    |htextalign
    |Horizontal text alignment of the text within the widgets rectangle. Could be "left", "center" or "right". Default is "center"
    |-
    |vtextalign
    |Vertical text alignment of the text within the widgets rectangle. Could be "top", "middle" or "bottom". Default is "middle"
    |-
    |bold
    |If set to "1", the font will be displayed as bold font. (If supported by the font)
    |-
    |italic
    |If set to "1", the font will be displayed as italic font. (If supported by the font)
    |-
    |fontid
    |The fontid to use for the font. Please read the fonts section for loading and using fonts. If no fontid is given, the default font from the skin or definiton parameters is used.
    |-
    |fontsize
    |The size for the font. This is a virtual font size, which is scaled to fit to the physical screen. If not fontsize if given, the default skin fontsize is used.
    |-
    |iconfontsize
    |The size for the font if an icon is shown. This is a virtual font size, which is scaled to fit to the physical screen. Only required, if the caption could be either a text or an icon (eg. if it comes from a variable, or for the options of a dropdown), otherwise it is sufficient to use fontsize. If not given, fontsize is used.
    |-
    |fontsize1, fontsize2 ...
    |The size for the font of a further caption (caption1, caption2 ...), regardless if it is a text or an icon. If not given, fontsize is used for a text and iconfontsize is used for an icon. "fontsize" is the same as "fontsize0".
    |-
    |textcolor
    |The color of the text in hexedecimal RGBA format. It has to start with a pound sign (eg: #ff00ffff). Please use only low capital chars. If not textcolor if given, the default skin textcolor is used.
    |-
    |shorten
    |If set to "1", the txt will be shortened rather then havng a line break, Defaults to "0"
    |-
    |caption
    |This defines the text to show. You can use fixed strings, but it is recommended to use a variable , which will be replaced at runtime. If the caption starts with icon: then the icon name follwed the colon is used (eg. icon:help). For icons you can also add a color as well (eg. icon:info color:$var(red) )
    |-
    |caption0, caption1, caption2 ...
    |A widget can have several captions, only one of them is shown. The first one (caption0) is shown when the page is created, use the option of the action updatewidget to show another one. "caption" is the same as "caption0" and "secondcaption" is the same as "caption1". If both are given, the numbered attribute is used. Each caption should either be a text or an icon, and should not change between them.
    |-
    |bold1, italic1, textcolor1, fontid1, htextalign1, vtextalign1, shorten1, lines1 ...
    |The text attributes of a further caption (caption1, caption2 ...). If not given, the attribute of the first caption is used. An attribute without a number is the same as the attribute with the number 0 (eg. "bold" is the same as "bold0").
    |-
    |clock
    |If you set this attribute to "1", the widget will show the current time. Time format will come from the language settings (in future versions)
    |-
    |date
    |If you set this attribute to "1", the widget will show the current date. Date format wiill come from the language settings (in future versions)
    |}</div>

    Below you see an example for a textfield definition
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name='Text Volume' type='TEXTFIELD' posx='left' posy='middle' width='%30' height='of:width:self' fontsize='%h20' caption='Volume' />
    <element name='Button Play' type='BUTTON' posx='left' posy='middle' width='%10' height='of:width:self' picturenormal='button square*' fontsize='%h30' iconfontsize='%h70' caption0='icon:media_play' caption1='Play' caption2='Start' fontsize2='%h20' />
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self,**kwargs):
        super().__init__()

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        """ Reads further Widget attributes from a xml node """
        return self.ParseXMLBaseNode(oXMLNode,oParentScreenPage , uAnchor)

    def Create(self,oParent:Widget) -> bool:
        """ creates the Widget """
        if self.CreateBase(Parent=oParent,Class=cLabel):
            self.oParent.add_widget(self.oObject)
            self.oObject.bind(on_q_release=self.On_Button_Up)
            self.oObject.bind(on_q_press=self.On_Button_Down)
            self.oObject.bind(on_gesture=self.On_Gesture)
            return True
        return False
