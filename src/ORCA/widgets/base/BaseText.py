# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                        import annotations
from typing                            import TYPE_CHECKING
from typing                            import Union
from typing                            import Dict
from typing                            import List
from typing                            import Callable

from copy                              import copy
import random
import re

from xml.etree.ElementTree             import Element

from kivy.logger                       import Logger
from kivy.metrics                      import dp,sp
from kivy.uix.widget                   import Widget

from ORCA.utils.LogError               import LogError
from ORCA.utils.typeconvert            import ToBool
from ORCA.utils.typeconvert            import ToInt
from ORCA.utils.XML                    import GetXMLBoolAttribute
from ORCA.utils.XML                    import GetXMLTextAttribute
from ORCA.vars.Replace                 import ReplaceVars
from ORCA.widgets.helper.CaptionItem   import cCaptionItem
from ORCA.widgets.helper.WidgetType    import eWidgetType
from ORCA.widgets.helper.HexColor      import GetColorFromHex
from ORCA.widgets.helper.HexColor      import GetHexFromColor
from ORCA.widgets.helper.HexColor      import aColorUndefined
from ORCA.widgets.helper.HexColor      import uColorUndefined
from ORCA.vars.Access                  import SetVar
from ORCA.widgets.base.BaseBase         import cWidgetBaseBase

from ORCA.Globals                       import Globals

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage
    from ORCA.widgets.base.Base     import cWidgetBase

__all__ = ['cWidgetBaseText']


class cWidgetBaseText(cWidgetBaseBase):
    # BaseText Class for all ORCA widgets with Text Capabilities
    def __init__(self,**kwargs):

        super().__init__(**kwargs)

        self.bIsClock:bool                              = False
        self.bIsDate:bool                               = False
        self.bNoTextSize:bool                           = False
        self.dActionPars:Dict[str,str]                  = {} # Actionpars will be passed to Actions within command set, existing pars will be replaced!
        self.dKwArgs:Dict                               = {}
        # all captions with their text attributes, 0 = caption (caption0), 1 = secondcaption (caption1), 2 = caption2 ...
        self.aCaptionItems:List[cCaptionItem]           = [cCaptionItem()]
        # number of the shown caption
        self.iCaptionIndex:int                          = 0

    @property
    def oCaptionItem(self) -> cCaptionItem:
        """ The shown caption """
        return self.aCaptionItems[self.iCaptionIndex]

     # noinspection PyUnresolvedReferences
    def ParseXMLBaseNode (self,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:

        try:
            super().ParseXMLBaseNode(oXMLNode, oParentScreenPage, uAnchor)
            self.bIsClock           =   GetXMLBoolAttribute(oXMLNode=oXMLNode, uTag='clock',        bMandatory=False, bDefault=False)
            self.bIsDate            =   GetXMLBoolAttribute(oXMLNode=oXMLNode, uTag='date',         bMandatory=False, bDefault=False)
            self._ParseCaptions(oXMLNode=oXMLNode)
            self.PrepareCaption(uCaption=self.aCaptionItems[0].uOrgCaption,iIndex=0)
            Globals.oTheScreen.oFonts.dUsedFonts[self.oCaptionItem.uFontIndex]=True
            return True
        except Exception as e:
            LogError(uMsg='Error parsing widget from element (Text):['+self.uName+']',oException=e)
            return False

    def _ParseCaptions(self,*,oXMLNode:Element) -> None:
        """
        Reads all captions (caption0, caption1, caption2 ...) and their text attributes (bold0, bold1, bold2 ...).
        An attribute without a number is the same as the attribute with the number 0, secondcaption is the same as caption1,
        the numbered attribute has priority. If a text attribute is not given for a caption, the one of caption 0 is used
        """
        dAliases:Dict[str,str] = {'caption1':'secondcaption'}
        dValues:Dict[str,str]  = {'bold':'0','italic':'0','shorten':'0','lines':'0','htextalign':'center','vtextalign':'middle','fontid':self.oDef.uDefaultFont,'textcolor':uColorUndefined}
        iLastIndex:int         = 1
        iIndex:int
        uTag:str
        uFontSize:str
        uIconFontSize:str
        oItem:cCaptionItem

        def GetValue(uName:str,uDefault:str) -> str:
            """ Returns the attribute for the caption iIndex """
            uNumberedName:str = f'{uName}{iIndex}'
            uAlias:str        = dAliases.get(uNumberedName,'')
            if iIndex == 0:
                uAlias = uName
            if uNumberedName not in oXMLNode.attrib and uAlias != '':
                uNumberedName = uAlias
            return GetXMLTextAttribute(oXMLNode=oXMLNode,uTag=uNumberedName,bMandatory=False,vDefault=uDefault)

        for uTag in oXMLNode.attrib:
            if re.fullmatch('caption[0-9]{1,2}',uTag):
                iLastIndex = max(iLastIndex,int(uTag[7:]))

        self.iCaptionIndex = 0
        self.aCaptionItems = []
        for iIndex in range(iLastIndex+1):
            oItem = cCaptionItem()
            oItem.uOrgCaption = GetValue('caption','')
            if iIndex == 0:
                # the values of caption 0 are the defaults for the other ones
                for uTag in dValues:
                    dValues[uTag] = GetValue(uTag,dValues[uTag])
                uFontSize           = GetValue('fontsize','0')
                uIconFontSize       = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='iconfontsize',bMandatory=False,vDefault=uFontSize)
                oItem.fTextFontSize = self._ParseFontSize(uFontSize=uFontSize)
                oItem.fIconFontSize = self._ParseFontSize(uFontSize=uIconFontSize)
            else:
                oItem.fTextFontSize = self.aCaptionItems[0].fTextFontSize
                oItem.fIconFontSize = self.aCaptionItems[0].fIconFontSize
                uFontSize           = GetValue('fontsize','')
                if uFontSize != '':
                    oItem.fTextFontSize   = self._ParseFontSize(uFontSize=uFontSize)
                    oItem.fIconFontSize   = oItem.fTextFontSize
                    oItem.bHasOwnFontSize = True

            oItem.bBold         = ToBool(GetValue('bold',      dValues['bold']))
            oItem.bItalic       = ToBool(GetValue('italic',    dValues['italic']))
            oItem.bShorten      = ToBool(GetValue('shorten',   dValues['shorten']))
            oItem.iLines        = ToInt (GetValue('lines',     dValues['lines']))
            oItem.uhTextAlign   = GetValue('htextalign',       dValues['htextalign'])
            oItem.uvTextAlign   = GetValue('vtextalign',       dValues['vtextalign'])
            oItem.uOrgFontIndex = GetValue('fontid',           dValues['fontid'])
            oItem.aOrgTextColor = self._ParseTextColor(uTextColor=GetValue('textcolor',dValues['textcolor']))
            oItem.ResetState(uCaption='')
            if iIndex > 0 and oItem.uOrgCaption != '':
                Globals.oTheScreen.oFonts.dUsedFonts[oItem.uOrgFontIndex] = True
            self.aCaptionItems.append(oItem)

    def _ParseTextColor(self,*,uTextColor:str) -> List[float]:
        """ Converts the text color of the xml attribute, uses the default of the widget type, if it is not given """
        aTextColor:List[float] = GetColorFromHex(uTextColor)

        if aTextColor == aColorUndefined:
            if self.eWidgetType == eWidgetType.Button or self.eWidgetType == eWidgetType.DropDown or self.eWidgetType == eWidgetType.Switch:
                aTextColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color font button')
            elif self.eWidgetType == eWidgetType.TextField or self.eWidgetType == eWidgetType.TextInput or self.eWidgetType == eWidgetType.Slider:
                aTextColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color font text')
            elif self.eWidgetType == eWidgetType.FileViewer or self.eWidgetType == eWidgetType.Settings:
                aTextColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color font file')
            if aTextColor == aColorUndefined:
                aTextColor = GetColorFromHex('#FFFFFFFF')
        return aTextColor

    def _ParseFontSize(self,*,uFontSize:str) -> float:
        """ Converts the font size of the xml attribute, uses the default of the widget type, if it is not given """

        fFontSize:float

        if uFontSize == '0':
            if self.eWidgetType == eWidgetType.Button or self.eWidgetType == eWidgetType.DropDown or self.eWidgetType == eWidgetType.Switch:
                uFontSize = self.oDef.uFontSize_Button
            elif self.eWidgetType == eWidgetType.TextField or self.eWidgetType == eWidgetType.TextInput or self.eWidgetType == eWidgetType.Slider:
                uFontSize = self.oDef.uFontSize_Text
            elif self.eWidgetType == eWidgetType.FileViewer or self.eWidgetType == eWidgetType.Settings:
                uFontSize = self.oDef.uFontSize_File

        # todo: check where to scale fonts
        if uFontSize[0] == 'd':
            return dp(uFontSize[1:])   *self.fRationX
        elif uFontSize[0] == 's':
            return sp(uFontSize[1:])  *self.fRationX
        elif uFontSize.startswith('%h'):
            return (int(uFontSize[2:])*self.iHeight)/100 # *self.fRationY
        elif uFontSize.startswith('%w'):
            return (int(uFontSize[2:])*self.iWidth)/100 # *self.fRationX

        fFontSize = ToInt(uFontSize)
        if fFontSize != 0:
            Logger.warning('Depreciated absolute fontsize used:'+self.uName+ ' from:'+self.uPageName)
        return fFontSize

    def CreateBase(self,Parent:Widget,Class:Union[Callable,str]) -> bool:

        try:
            super().CreateBase(Parent, Class)
            fFontSize:float  = self.CalcFontSize()
            uFontIndex:str   = self.oCaptionItem.uFontIndex
            for uKey,vValue in self.oCaptionItem.GetTextArgs().items():
                self.AddArg(uKey,vValue)
            if not self.bNoTextSize:
                self.AddArg('text_size',        (self.iWidth,self.iHeight))
            self.AddArg('foreground_color',     self.oCaptionItem.aTextColor)
            if self.aCaptionItems[0].uOrgCaption == '':
                # the caption has been set by the widget itself (eg textinput)
                self.aCaptionItems[0].uOrgCaption = self.oCaptionItem.uCaption

            if fFontSize > 0:
                # a further unicode bug in kivy: font_size just except strings not unicode strings
                self.AddArg('font_size',str(fFontSize)+'px')

            # Fonts are loaded at initialisation, but if we load elements at runtime, the font might not be registered
            if not uFontIndex in Globals.oTheScreen.oFonts.dUsedFonts:
                oFont=Globals.oTheScreen.oFonts.dFonts[uFontIndex]
                oFont.Register()
                Globals.oTheScreen.oFonts.dUsedFonts[uFontIndex]=True

            if self.bIsClock or self.bIsDate:
                fRandom:float=random.random()
                if self.bIsClock:
                    Globals.oNotifications.RegisterNotification(uNotification='on_second', fNotifyFunction=self.UpdateTimerWidget, uDescription=f'Update widget time for object {fRandom} :{self.uName}', bQuiet=True)
                if self.bIsDate:
                    Globals.oNotifications.RegisterNotification(uNotification='on_day', fNotifyFunction=self.UpdateTimerWidget, uDescription=f'Update widget date  for object {fRandom} :{self.uName}')

            return True
        except Exception as e:
            LogError(uMsg='Can\'t create widget (Text):'+self.uName,oException=e)
            return False

    def UpdateTimerWidget(self,**kwargs):

        if Globals.oTheScreen.oCurrentPage == self.oParentScreenPage:
            if self.bIsClock:
                SetVar('LOCALTIME', Globals.oLanguage.GetLocalizedTime(Globals.bClockWithSeconds))
            if self.bIsDate:
                SetVar('LOCALDATE', Globals.oLanguage.GetLocalizedDate(Globals.bLongDate, Globals.bLongMonth, Globals.bLongDay))

            self.UpdateWidget()

    def CalcFontSize(self) -> float:
        """ Calculates the font size of the shown caption """
        return self.oCaptionItem.GetFontSize() / self.oDef.fRationX

    def CopyCaptionItems(self) -> None:
        """ Needs to be called for a copy of a widget, otherwise the captions are shared with the original widget """
        self.aCaptionItems = [copy(oItem) for oItem in self.aCaptionItems]

    def UpdateWidget(self) -> bool:
        super().UpdateWidget()
        return self.ShowCaption(iIndex=0)

    def SetCaption(self,uCaption:str) -> bool:
        """ Sets a new (first) caption and shows it. If the caption is bound to a var, the next update shows the var again """
        super().SetCaption(uCaption)
        self.aCaptionItems[0].SetOrgCaption(uCaption=uCaption)
        return self.DisplayCaption(uCaption=uCaption,iIndex=0)

    def ShowCaption(self,*,iIndex:int) -> bool:
        """ Shows one of the captions. If there is no such caption (or a further caption is empty), the shown caption is kept """
        uCaption:str

        if iIndex >= len(self.aCaptionItems):
            return True
        uCaption = self.aCaptionItems[iIndex].uOrgCaption
        if iIndex > 0 and self._ReplaceCaptionVars(uCaption=uCaption) == '':
            return True
        return self.DisplayCaption(uCaption=uCaption,iIndex=iIndex)

    # noinspection PyMethodMayBeStatic
    def _ReplaceCaptionVars(self,*,uCaption:str) -> str:
        """ Replaces the vars, returns an empty string, if the var does not exist """
        uRet:str = ReplaceVars(uCaption)
        if uRet.startswith('$var(') or uRet.startswith('$lvar('):
            return ''
        return uRet

    def PrepareCaption(self,*,uCaption:str,iIndex:int) -> None:
        """ Selects the caption and sets its text, font and icon to show, without changing the kivy object. Does not change the original caption """
        oItem:cCaptionItem = self.aCaptionItems[iIndex]

        self.iCaptionIndex = iIndex
        oItem.ResetState(uCaption=self._ReplaceCaptionVars(uCaption=uCaption))

        if oItem.uCaption.startswith('icon:'):
            self.HandleIcon(oItem=oItem)

        # a caption with the list of a dropdown will be split by the dropdown later
        if oItem.uCaption != '' and not ':::' in oItem.uCaption:
            if not oItem.SetType(bIsIcon=oItem.bIcon):
                Logger.warning(f'Caption {iIndex} has been changed between text and icon: {self.uName} from: {self.uPageName}')

    def DisplayCaption(self,*,uCaption:str,iIndex:int) -> bool:
        """ Shows the given text or icon with its text attributes. Does not change the original caption """
        self.PrepareCaption(uCaption=uCaption,iIndex=iIndex)
        if self.oObject:
            for uKey,vValue in self.oCaptionItem.GetTextArgs().items():
                setattr(self.oObject,uKey,vValue)
            self.oObject.font_size = self.CalcFontSize()
        return True

    def HandleIcon(self,*,oItem:cCaptionItem) -> None:
        """ Converts the name of the icon to its character, and sets font, scale and color """

        uIcon:str = oItem.uCaption[5:]
        iPos:int  = uIcon.find(' color:')
        if iPos > 0:
            aIconColor:List[float] = GetColorFromHex(uIcon[iPos + 7:])
            uIcon                  = uIcon[:iPos]
            if aIconColor != aColorUndefined and not oItem.bIgnoreIconColor:
                oItem.aTextColor = aIconColor

        dIcon = Globals.dIcons.get(uIcon)
        if dIcon:
            oItem.uCaption = dIcon['char']
            if dIcon['fontname']:
                oItem.uFontIndex = dIcon['fontname']
                oItem.bIcon      = True
            oItem.fScale = dIcon['scale']
        else:
            if not ':::' in uIcon:
                LogError(uMsg= f"Cant find Icon: Widget: {self.uName} Icon: '{uIcon}'")

    def SetWidgetFontStyle(self,bBold:Union[bool,None],bItalic:Union[bool,None],uColor:Union[str,None]) -> bool:

        super().SetWidgetFontStyle(bBold,bItalic,uColor)

        # the style is changed for all captions
        for oItem in self.aCaptionItems:
            if bBold is not None:
                oItem.bBold = bBold
            if bItalic is not None:
                oItem.bItalic = bItalic
            if uColor is not None:
                oItem.SetTextColor(aTextColor=GetColorFromHex(uColor))

        if self.oObject:
            if bBold is not None:
                self.oObject.bold = self.oCaptionItem.bBold
            if bItalic is not None:
                self.oObject.italic = self.oCaptionItem.bItalic
            if uColor is not None:
                self.oObject.color = self.oCaptionItem.aTextColor
        return True

    def GetWidgetFontStyle(self,uType:str) -> str:
        super().GetWidgetFontStyle(uType)
        uRet:str = 'error'
        try:
            if uType=='bold':
                uRet='0'
                if self.oCaptionItem.bBold:
                    uRet='1'
            elif uType=='italic':
                uRet='0'
                if self.oCaptionItem.bItalic:
                    uRet='1'
            elif uType=='textcolor':
                uRet=GetHexFromColor(self.oCaptionItem.aTextColor)
        except Exception:
            pass
        return uRet

    def GetCaption(self) -> str:
        return self.oCaptionItem.uCaption

