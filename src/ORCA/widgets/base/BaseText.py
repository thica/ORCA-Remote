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
from ORCA.utils.typeconvert            import ToInt
from ORCA.utils.XML                    import GetXMLBoolAttribute
from ORCA.utils.XML                    import GetXMLTextAttribute
from ORCA.utils.XML                    import GetXMLIntAttribute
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
        self.bBold:bool                                 = False
        self.bShorten:bool                              = False
        self.bItalic:bool                               = False
        self.bIcon:bool                                 = False
        self.bNoTextSize:bool                           = False
        self.dActionPars:Dict[str,str]                  = {} # Actionpars will be passed to Actions within command set, existing pars will be replaced!
        self.dKwArgs:Dict                               = {}
        self.iFontSize:int                              = 30
        self.iLines:int                                 = 0
        self.aTextColor:List[float]                     = GetColorFromHex('#FFFFFFFF')
        self.uFontIndex:str                             = 'Sans'
        self.uhTextAlign:str                            = 'center'
        self.uOrgFontIndex:str                          = self.uFontIndex
        self.uvTextAlign:str                            = 'top'
        # the data: all captions, 0 = caption (caption0), 1 = secondcaption (caption1), 2 = caption2 ...
        self.aCaptionItems:List[cCaptionItem]           = [cCaptionItem(uOrgCaption='',fTextFontSize=30,fIconFontSize=50)]
        # the display: number of the shown caption, and the caption as shown (vars replaced, icon converted to its character)
        self.iCaptionIndex:int                          = 0
        self.uCaption:str                               = ''

     # noinspection PyUnresolvedReferences
    def ParseXMLBaseNode (self,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:

        try:
            super().ParseXMLBaseNode(oXMLNode, oParentScreenPage, uAnchor)
            self.uCaption           = ''
            self.bIsClock           =   GetXMLBoolAttribute(oXMLNode=oXMLNode, uTag='clock',        bMandatory=False, bDefault=False)
            self.bIsDate            =   GetXMLBoolAttribute(oXMLNode=oXMLNode, uTag='date',         bMandatory=False, bDefault=False)
            self.uhTextAlign        =   GetXMLTextAttribute (oXMLNode=oXMLNode,uTag='htextalign',   bMandatory=False, vDefault='center')
            self.uvTextAlign        =   GetXMLTextAttribute (oXMLNode=oXMLNode,uTag='vtextalign',   bMandatory=False, vDefault='middle')
            self.bShorten           =   GetXMLBoolAttribute (oXMLNode=oXMLNode,uTag='shorten',      bMandatory=False, bDefault=False)
            self.bBold              =   GetXMLBoolAttribute (oXMLNode=oXMLNode,uTag='bold',         bMandatory=False, bDefault=False)
            self.bItalic            =   GetXMLBoolAttribute (oXMLNode=oXMLNode,uTag='italic',       bMandatory=False, bDefault=False)
            self.iLines             =   GetXMLIntAttribute  (oXMLNode=oXMLNode,uTag='lines',        bMandatory=False, iDefault=0)
            self.uFontIndex         =   GetXMLTextAttribute (oXMLNode=oXMLNode,uTag='fontid',       bMandatory=False, vDefault=self.oDef.uDefaultFont)
            self.uOrgFontIndex      =   self.uFontIndex
            uFontSize:str           =   GetXMLTextAttribute (oXMLNode=oXMLNode,uTag='fontsize',                 bMandatory=False, vDefault='0')
            uIconFontSize:str       =   GetXMLTextAttribute (oXMLNode=oXMLNode,uTag='iconfontsize',             bMandatory=False, vDefault=uFontSize)
            fTextFontSize:float     =   self._ParseFontSize(uFontSize=uFontSize)
            fIconFontSize:float     =   self._ParseFontSize(uFontSize=uIconFontSize)
            self.aTextColor         =   GetColorFromHex(GetXMLTextAttribute (oXMLNode=oXMLNode,uTag='textcolor',bMandatory=False, vDefault=uColorUndefined))
            self._ParseCaptions(oXMLNode=oXMLNode,fTextFontSize=fTextFontSize,fIconFontSize=fIconFontSize)
            self.PrepareCaption(uCaption=self.aCaptionItems[0].uOrgCaption,iIndex=0)
            Globals.oTheScreen.oFonts.dUsedFonts[self.uFontIndex]=True

            if self.aTextColor == aColorUndefined:
                if self.eWidgetType == eWidgetType.Button or self.eWidgetType == eWidgetType.DropDown or self.eWidgetType == eWidgetType.Switch:
                    self.aTextColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color font button')
                elif self.eWidgetType == eWidgetType.TextField or self.eWidgetType == eWidgetType.TextInput or self.eWidgetType == eWidgetType.Slider:
                    self.aTextColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color font text')
                elif self.eWidgetType == eWidgetType.FileViewer or self.eWidgetType == eWidgetType.Settings:
                   self.aTextColor = Globals.oTheScreen.oSkin.dSkinAttributes.get('color font file')
                elif self.eWidgetType == eWidgetType.BackGround:
                    self.aTextColor = GetColorFromHex('#FFFFFFFF')
                if self.aTextColor == aColorUndefined:
                    self.aTextColor = GetColorFromHex('#FFFFFFFF')

            return True
        except Exception as e:
            LogError(uMsg='Error parsing widget from element (Text):['+self.uName+']',oException=e)
            return False

    def _ParseCaptions(self,*,oXMLNode:Element,fTextFontSize:float,fIconFontSize:float) -> None:
        """
        Reads all captions: caption0, caption1, caption2 ... and the font sizes, which belong to a single caption: fontsize0, fontsize1 ...
        caption is the same as caption0, secondcaption is the same as caption1, the numbered attribute has priority
        """
        dAliases:Dict[int,str] = {0:'caption',1:'secondcaption'}
        iLastIndex:int         = 1
        iIndex:int
        uTag:str
        uOrgCaption:str
        uFontSize:str
        oCaptionItem:cCaptionItem

        for uTag in oXMLNode.attrib:
            if re.fullmatch('caption[0-9]{1,2}',uTag):
                iLastIndex = max(iLastIndex,int(uTag[7:]))

        self.aCaptionItems = []
        for iIndex in range(iLastIndex+1):
            uOrgCaption  = ''
            if iIndex in dAliases:
                uOrgCaption = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag=dAliases[iIndex],bMandatory=False,vDefault='')
            uOrgCaption  = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag=f'caption{iIndex}', bMandatory=False,vDefault=uOrgCaption)
            uFontSize    = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag=f'fontsize{iIndex}',bMandatory=False,vDefault='')
            oCaptionItem = cCaptionItem(uOrgCaption=uOrgCaption,fTextFontSize=fTextFontSize,fIconFontSize=fIconFontSize)
            if uFontSize != '':
                oCaptionItem.SetFontSize(fFontSize=self._ParseFontSize(uFontSize=uFontSize))
            self.aCaptionItems.append(oCaptionItem)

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
            self.CalcFontSize()
            self.AddArg('halign',               self.uhTextAlign)
            self.AddArg('valign',               self.uvTextAlign)
            self.AddArg('italic',               self.bItalic)
            self.AddArg('bold',                 self.bBold)
            self.AddArg('max_lines',            self.iLines)
            self.AddArg('shorten',              self.bShorten)
            if not self.bNoTextSize:
                self.AddArg('text_size',        (self.iWidth,self.iHeight))
            self.AddArg('color',                self.aTextColor)
            self.AddArg('foreground_color',     self.aTextColor)
            self.AddArg('font_name',            self.uFontIndex)
            self.AddArg('text'     ,            self.uCaption)
            if self.aCaptionItems[0].uOrgCaption == '':
                # the caption has been set by the widget itself (eg textinput)
                self.aCaptionItems[0].uOrgCaption = self.uCaption

            #self.oObject.shorten=   True
            if self.iFontSize > 0:
                # a further unicode bug in kivy: font_size just except strings not unicode strings
                self.AddArg('font_size',str(self.iFontSize)+'px')

            # Fonts are loaded at initialisation, but if we load elements at runtime, the font might not be registered
            if not self.uFontIndex in Globals.oTheScreen.oFonts.dUsedFonts:
                oFont=Globals.oTheScreen.oFonts.dFonts[self.uFontIndex]
                oFont.Register()
                Globals.oTheScreen.oFonts.dUsedFonts[self.uFontIndex]=True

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

    def CalcFontSize(self) -> int:
        """ Calculates the font size of the shown caption """
        fFontSize:float = self.aCaptionItems[self.iCaptionIndex].fFontSize
        if self.bIcon:
            self.iFontSize = int(fFontSize * self.fScale) / self.oDef.fRationX
        else:
            self.iFontSize = fFontSize / self.oDef.fRationX
        return self.iFontSize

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
        """ Sets the text, font and icon to show, without changing the kivy object. Does not change the original caption """
        self.iCaptionIndex  = iIndex
        self.uCaption       = self._ReplaceCaptionVars(uCaption=uCaption)
        self.bIcon          = False
        self.uFontIndex     = self.uOrgFontIndex

        if self.uCaption.startswith('icon:'):
            self.HandleIcon()

        # a caption with the list of a dropdown will be split by the dropdown later
        if self.uCaption != '' and not ':::' in self.uCaption:
            if not self.aCaptionItems[iIndex].SetType(bIsIcon=self.bIcon):
                Logger.warning(f'Caption {iIndex} has been changed between text and icon: {self.uName} from: {self.uPageName}')

    def DisplayCaption(self,*,uCaption:str,iIndex:int) -> bool:
        """ Shows the given text or icon. Does not change the original caption """
        self.PrepareCaption(uCaption=uCaption,iIndex=iIndex)
        if self.oObject:
            self.CalcFontSize()
            self.oObject.font_name = self.uFontIndex
            self.oObject.text      = self.uCaption
            self.oObject.font_size = self.iFontSize
        return True

    def HandleIcon(self, oWidget:Union[cWidgetBase,None] = None) -> None:

        if oWidget is None:
            oWidget = self

        uIcon  = oWidget.uCaption[5:]
        iPos   = uIcon.find(' color:')
        if iPos > 0:
            uColor = uIcon[iPos + 7:]
            uIcon = uIcon[:iPos]
            oWidget.aTextColor = GetColorFromHex(uColor)


        uIcon2:str=uIcon
        iPos:int = uIcon2.find(':::')
        if iPos>0:
            # uIcon2=uIcon2[:iPos] # Todo: Enable after we figured out why dropdowns will not work anymore
            pass
        dIcon = Globals.dIcons.get(uIcon2)
        if dIcon:
            oWidget.uCaption = dIcon['char']
            if dIcon['fontname']:
                oWidget.uFontIndex = dIcon['fontname']
                self.bIcon = True
            oWidget.fScale = dIcon['scale']
        else:
            if not ':::' in uIcon:
                LogError(uMsg= f"Cant find Icon: Widget: {oWidget.uName} Icon: '{uIcon}'")

    def SetWidgetFontStyle(self,bBold:Union[bool,None],bItalic:Union[bool,None],uColor:Union[str,None]) -> bool:

        super().SetWidgetFontStyle(bBold,bItalic,uColor)

        if bBold is not None:
            self.bBold = bBold
            if self.oObject:
                self.oObject.bold = self.bBold
        if bItalic is not None:
            self.bItalic = bItalic
            if self.oObject:
                self.oObject.italic = self.bItalic
        if uColor is not None:
            self.aTextColor = GetColorFromHex(uColor)
            if self.oObject:
                self.oObject.color = self.aTextColor
        return True

    def GetWidgetFontStyle(self,uType:str) -> str:
        super().GetWidgetFontStyle(uType)
        uRet:str = 'error'
        try:
            if uType=='bold':
                uRet='0'
                if self.bBold:
                    uRet='1'
            elif uType=='italic':
                uRet='0'
                if self.bItalic:
                    uRet='1'
            elif uType=='textcolor':
                uRet=GetHexFromColor(self.aTextColor)
        except Exception:
            pass
        return uRet

    def GetCaption(self) -> str:
        return self.uCaption

