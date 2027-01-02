# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING
from typing                             import List
from typing                             import Union
from copy                               import copy
from xml.etree.ElementTree              import Element
from kivy.uix.dropdown                  import DropDown

from kivy.uix.widget                    import Widget
from kivy.uix.button                    import Button
from ORCA.widgets.helper.HexColor       import GetColorFromHex
from ORCA.widgets.helper.HexColor       import aColorUndefined
from ORCA.widgets.Button                import cWidgetButton
from ORCA.widgets.core.TouchRectangle   import cTouchRectangle
from ORCA.utils.LogError                import LogError
from ORCA.vars.Replace                  import ReplaceVars
from ORCA.vars.Actions                  import Var_GetArray
from ORCA.utils.XML                     import GetXMLBoolAttribute
from ORCA.utils.XML                     import GetXMLTextAttribute
from ORCA.utils.Path                    import cPath

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetDropDown']


# noinspection PyUnresolvedReferences
class cWidgetDropDown(cWidgetButton):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-DROPDOWN
    WikiDoc:TOCTitle:DropDown
    = DROPDOWN =

    The dropdown list widget is one of the core widgets. It is based on a button widget, which adds further option buttons linked to the button, when the button is clicked
    If you press a button from the options buttons, an action is triggered
    The "DROPDOWNVALUE" value is added to the action pars which refers to the button text
    The "DROPDOWNINDEX" index is added to the action pars which refers to the button order, eg: "0" is the first button in the list

    The button widget shares the common widget attributes and the button widget attributes.
    The following attributes are additional attributes to button widget attributes:
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "DROPDOWN". Capital letters!
    |-
    |captions
    |List of captions for all option buttons. This is a comma separated list. You can pass $DIRLIST[mypath] as captions, which then expands to the list of folders within that path. You can pass an array of variables as well. In this case, you need to pass the variable name (without $var() (MyBottonText:::Myarray[]). Each of the elements will be seen as a variable, which will be expanded at runtime. The option buttons use fontsize and iconfontsize, the numbered font sizes (fontsize0, fontsize1 ...) are used for the captions of the dropdown itself only
    |-
    |actions
    |List of actions for each option button. This is a comma separated list. This list must match the numer of captions. If you do not want to bind a caption, leave it as a comma seperated empty list (e.g. ",,,,"). If you pass only one action, than this will be called for all events. In all cases, a function var will be passed with the value of the selected option. (eg. MYACTION_parameter_DROPDOWNVALUE)
    |-
    |framecolor
    |If you want a colored frame around the dropdown, this specifies the frame color.
    |-
    |framewidth
    |If you want a colored frame around the dropdown, this specifies the frame width, either in relative pixels or in percentage, If not given, a defult vaule will be used
    |-
    |sorted
    |(0/1) If set, the captions of the dropdown will be sorted, It will not sort the actions, so use it only if you use the same action for each item
    |-
    |setcaption
    |(0/1) If set, the caption of the main button will be set to the selected dropdown value
    |}</div>

    Below you see an example for a dropdown widget
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name="Dropdown" type="DROPDOWN" fontsize='%h50' caption='My Dropdown' captions='Option 1,Option 2,Option 3,Option 4' actions=',,,' htextalign='center' vtextalign='middle' picturenormal="button wide*" framecolor='$var(dimmed)' framewidth='500'/>
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self,**kwargs):
        super().__init__(**kwargs)
        self.aDropDownButtons:List[cWidgetButton]   = []
        self.aCaptions:List[str]                    = []
        self.aOrgActionNames:List[str]              = []
        self.aActionNames:List[str]                 = []
        self.oObjectDropDown:Union[DropDown,None]   = None
        self.oDimmer:Union[cTouchRectangle,None]    = None
        self.iFrameWidth:int                        = 0
        self.uActionNames:str                       = ''
        self.aFrameColor:List[float]                = aColorUndefined
        self.bSorted:bool                           = False
        self.oXMLNode:Union[Element,None]           = None
        self.iTmpAnchorWidth:int                    = 0
        self.iTmpAnchorHeight:int                   = 0
        self.bSetCaption:bool                       = False

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:

        uCaption:str = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='caption',bMandatory=False,vDefault='')
        bRet:bool    = super().InitWidgetFromXml(oXMLNode=oXMLNode,oParentScreenPage=oParentScreenPage, uAnchor=uAnchor)
        bDummy:bool
        oXMLNode.set('caption', uCaption)

        if bRet:
            self.aFrameColor        = GetColorFromHex(GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='framecolor',bMandatory=False,vDefault='$var(dimmed)'))
            # uFramewidth:str         = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='framewidth',  bMandatory=False,vDefault=str(int((self.oDef.iDefMaxX/self.fRationX)*0.03)))
            uFramewidth:str         = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='framewidth',  bMandatory=False,vDefault=str(int((self.oDef.iDefMaxX/self.fRationX)*0.05)))
            self.iFrameWidth,bDummy = self.CalculateWidth(uWidth=uFramewidth,iAnchorWidth=self.iWidth)
            self.iFrameWidth        = self.iFrameWidth / self.fRationX
            self.aCaptions          = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='captions', bMandatory=False,vDefault='unknown').split(',')
            self.aActionNames       = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='actions',  bMandatory=False,vDefault='').split(',')
            self.aOrgActionNames    = copy(self.aActionNames)
            self.bSorted            = GetXMLBoolAttribute(oXMLNode=oXMLNode,uTag='sorted',   bMandatory=False,bDefault=False)
            self.bSetCaption        = GetXMLBoolAttribute(oXMLNode=oXMLNode,uTag='setcaption', bMandatory=False,bDefault=False)
            self.oXMLNode           = oXMLNode

            # this is a little bit tricky
            # we should parse all dropdown button here as well, but then,
            # updatewidget for the dropdown would not work
            # so we do it in create, but at that time, the dimensions of the anchor is lost
            # so, we need to save the anchor dimensions here
            self.iTmpAnchorWidth = self.oTmpAnchor.iWidth
            self.iTmpAnchorHeight = self.oTmpAnchor.iHeight
        return bRet

    def Create(self, oParent: Widget) -> bool:

        bHasOwnFontSize:bool = any(oItem.bHasOwnFontSize for oItem in self.aCaptionItems)

        del self.aDropDownButtons[:]

        try:
            # fontsize0 belongs to the caption of the dropdown, not to the option buttons
            self.oXMLNode.attrib.pop('fontsize0',None)
            self.GetCaptions()
            if self.GetActions():
                for num in range(len(self.aCaptions)):
                    oBtn:cWidgetButton = cWidgetButton()
                    # we cant use the touchbutton object, as Buttonbehaviour not work on buttons on scolllayout
                    #oBtn.ClassName           = Button
                    oBtn.bIsDropButton        = True
                    # caption0 has priority over caption
                    self.oXMLNode.set('caption0',self.aCaptions[num])
                    self.oXMLNode.set('type','BUTTON')
                    # self.oXMLNode.set('action', self.aActionNames[num])
                    self.oXMLNode.set('action', 'NoAction')

                    if self.uAnchorName:
                        oTmpAnchor = self.oParentScreenPage.dWidgets[self.uAnchorName][0]
                        oTmpAnchor.iWidth  = self.iTmpAnchorWidth
                        oTmpAnchor.iHeight = self.iTmpAnchorHeight

                    oBtn.InitWidgetFromXml(oXMLNode=self.oXMLNode, oParentScreenPage=self.oParentScreenPage, uAnchor=self.uAnchorName)
                    # oBtn.SetCaption(self.aCaptions[num])
                    oBtn.iAnchorPosX          = 0
                    oBtn.iAnchorPosY          = 0
                    oBtn.iPosX                = 0
                    oBtn.iPosY                = 0
                    oBtn.uActionNameDoubleTap = ''
                    oBtn.uActionNameDownOnly  = ''
                    oBtn.uActionNameUpOnly    = ''
                    oBtn.uActionNameLongTap   = ''
                    oBtn.iButtonNum           = num

                    self.aDropDownButtons.append(oBtn)

            if self.oObjectDropDown is None:
                super(cWidgetDropDown, self).Create(oParent)


            if self.oObject is not None:
                self.oObjectDropDown=DropDown()
                #self.dismiss_on_select=True

                if self.bSorted:
                    self.aDropDownButtons = sorted(self.aDropDownButtons, key=lambda oDropDownButtons: ReplaceVars(oDropDownButtons.uCaption))

                for oWidget in self.aDropDownButtons:
                    oWidget.Create(oParent)

                    oWidget.oObject.size        = self.oObject.size
                    oWidget.oObject.text_size   = self.oObject.text_size

                    if oWidget.bIcon and self.bIcon and not bHasOwnFontSize:
                        oWidget.oObject.font_size = self.oObject.font_size

                    if (not oWidget.bIcon) and (not self.bIcon) and not bHasOwnFontSize:
                        oWidget.oObject.font_size = self.oObject.font_size

                    if (oWidget.bIcon) and (not self.bIcon):
                        oWidget.oObject.font_size = oWidget.CalcFontSize()


                    oWidget.uName               = '*DROPDOWNBUTTON*'+oWidget.uName
                    oKivyBtn:Button             = oWidget.oObject
                    oWidget.oParent.remove_widget(oKivyBtn)
                    oKivyBtn.size_hint_y            = None
                    oKivyBtn.unbind(on_q_release    = oWidget.On_Button_Up)
                    oKivyBtn.bind(on_q_release      = self.DropDownSelect)
                    self.oObjectDropDown.add_widget(oKivyBtn)
                self.oObject.bind(on_q_release  = self.OpenDropDown)
                self.oObjectDropDown.bind(on_dismiss = self.CloseDropDown)
                return True
            return False
        except Exception as e:
            LogError(uMsg='Can\'t create Dropdown',oException=e)
            return False

    def GetActions(self) -> bool:
        if len(self.aActionNames) == 1 and len(self.aCaptions) > 1:
            # noinspection PyUnusedLocal
            self.aActionNames = [self.aActionNames[0] for x in range(len(self.aCaptions))]

        if self.uActionNameLongTap == '':
            self.uActionNameLongTap = 'noaction'

        if len(self.aActionNames) != len(self.aCaptions) and len(self.aCaptions) > 0:
            LogError(uMsg=f'cWidgetDropDown: [{self.uName}] Captions do not match Actions: {self.uActionName}')
            return False
        else:
            return True

    def GetCaptions(self) -> None:
        aCaptions: List[str]
        uCaptions: str

        del self.aDropDownButtons[:]
        #if self.uCaption.endswith('[]'):
        if '[]' in self.uCaption:
            aCaptions           = self.uCaption.split(':::')
            self.uCaption       = aCaptions[0]
            uCaptions           = aCaptions[1]
            self.aCaptions      = Var_GetArray(uCaptions , 1)
            self.aCaptions      = ['$var('+item+')' for item in self.aCaptions]
            self.DisplayCaption(uCaption=self.uCaption,iIndex=self.iCaptionIndex)
        elif ':::' in self.uCaption:
            aCaptions           = self.uCaption.split(':::')
            self.uCaption       = aCaptions[0]
            self.aCaptions      = aCaptions[1:]
            # the captions are parsed again on each update, so the action list needs to be kept
            if self.uActionName != '':
                self.uActionNames = self.uActionName
                self.uActionName  = ''
            self.aActionNames   = ReplaceVars(self.uActionNames).split(':::')
            self.DisplayCaption(uCaption=self.uCaption,iIndex=self.iCaptionIndex)
        else:
            if self.aCaptions[0].startswith('$DIRLIST['):
                oPath:cPath = cPath(self.aCaptions[0][9:-1])
                self.aCaptions = oPath.GetFolderList()

    # noinspection PyUnusedLocal
    def OpenDropDown(self,instance:DropDown) -> None:
        """ opens the dropdown """
        Object=self.oObjectDropDown
        Object.open(self.oObject)
        self.oDimmer=cTouchRectangle(pos=(Object.pos[0]-self.iFrameWidth,Object.pos[1]-self.iFrameWidth),width=Object.width+self.iFrameWidth*2,height=Object.height+self.iFrameWidth*2,background_color=self.aFrameColor)
        self.oParent.add_widget(self.oDimmer)

    # noinspection PyUnusedLocal
    def CloseDropDown(self,instance:DropDown) -> None:
        """ closes the dropdown """
        self.oParent.remove_widget(self.oDimmer)

    def DropDownSelect(self,instance:DropDown) -> None:
        """ selects on item of dropdown """

        self.oObjectDropDown.dismiss()
        instance.oOrcaWidget.dActionPars['DROPDOWNVALUE'] = instance.text
        instance.oOrcaWidget.dActionPars['DROPDOWNINDEX'] = str(instance.oOrcaWidget.iButtonNum)
        instance.oOrcaWidget.uActionName = self.aActionNames[instance.oOrcaWidget.iButtonNum]
        instance.uTapType='up'
        instance.oOrcaWidget.On_Button_Down(instance)
        if self.bSetCaption:
            if instance.oOrcaWidget.bIcon:
                # not the text, as an icon is already converted to its character there
                self.SetCaption(ReplaceVars(instance.oOrcaWidget.aCaptionItems[0].uOrgCaption))
            else:
                self.SetCaption(instance.text)
        return

    def UpdateWidget(self) -> bool:
        return self.ShowCaption(iIndex=0)

    def ShowCaption(self,*,iIndex:int) -> bool:
        """ Shows one of the captions and recreates the list, as it can be part of the caption """
        uCaption:str

        if iIndex >= len(self.aCaptionItems):
            return True
        uCaption = ReplaceVars(self.aCaptionItems[iIndex].uOrgCaption)
        if iIndex > 0 and uCaption == '':
            return True
        if iIndex == 0:
            self.aActionNames = copy(self.aOrgActionNames)
        self.iCaptionIndex = iIndex
        self.uCaption      = uCaption
        if self.oObject:
            self.Create(self.oParent)
            # not self.uCaption, as an icon is already converted to its character there
            return self.DisplayCaption(uCaption=uCaption.split(':::')[0],iIndex=iIndex)
        return True

    def EnableWidget(self, *, bEnable:bool) -> bool:
        oButton:cWidgetButton
        super().EnableWidget(bEnable=bEnable)
        for oButton in self.aDropDownButtons:
            oButton.EnableWidget(bEnable=bEnable)
        return True
