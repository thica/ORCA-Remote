# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Union
from typing import List
from typing import Callable

from kivy.uix.scrollview                import ScrollView
from kivy.uix.gridlayout                import GridLayout
from kivy.uix.popup                     import Popup
from kivy.uix.togglebutton              import ToggleButton
from kivy.uix.boxlayout                 import BoxLayout
from kivy.uix.label                     import Label
from kivy.uix.checkbox                  import CheckBox

from kivy.uix.textinput                 import TextInput
from kivy.uix.widget                    import Widget
from kivy.uix.settings                  import SettingOptions
from kivy.metrics                       import dp

from ORCA.utils.Path                    import cPath
from ORCA.utils.typeconvert import ToList
from ORCA.vars.Replace                  import ReplaceVars
from ORCA.vars.Actions                  import Var_GetArray
from ORCA.widgets.core.MultiLineButton  import cMultiLineButton

from ORCA.settings.setttingtypes.Base   import GetActionList
from ORCA.settings.setttingtypes.Base   import GetGestureList
from ORCA.settings.setttingtypes.Base   import GetLanguageList
from ORCA.settings.setttingtypes.Base   import GetPageList
from ORCA.settings.setttingtypes.Base   import GetSendActionList
from ORCA.settings.setttingtypes.Base   import SettingSpacer
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs

from ORCA.Globals import Globals

__all__ = ['SettingScrollOptions',
           'ScrollOptionsPopUp']

class ScrollOptionsPopUp:
    """ Core Scroll Popup """
    def __init__(self, **kwargs):
        self.bNoValueChange:bool                        = False
        self.bAllWaysOnChange:bool                      = False
        self.bAddInputField:bool                        = False
        self.bIsLanguageInput:bool                      = False
        self.bStopVarTrigger:bool                       = False
        self.bIsOpen:bool                               = False
        self.oButtonCancel:Union[cMultiLineButton,None] = None
        self.oButtonOK: Union[cMultiLineButton, None]   = None
        self.oTextInput:Union[TextInput,None]           = None
        self.oContent:Union[GridLayout,None]            = None
        self.popup:Union[Popup,None]                    = None
        self.bMultiSelect:bool                          = False
        self.value:str                                  = kwargs.get('value','')
        self.aValues:List[str]                          = []
        self.title:str                                  = kwargs.get('title','')
        options:Union[List[str],str]                    = kwargs.get('options','')
        self.iHash:int                                  = 0
        self.aButtons:List[ToggleButton]                = []
        self.aCheckBoxes:List[CheckBox]                 = []
        self.aLabels:List[Label]                        = []
        #to emululete a widget behaviour
        self.text:str                                   =''

        if type(options) is str:
            self.options=[options]
        else:
            self.options=options

        if len(self.options)>0:
            if self.options[0]=='$LANGUAGELIST':
                self.bIsLanguageInput=True

        uRet=kwargs.get('novaluechange')
        if uRet:
            self.bNoValueChange=(uRet=='1')
            self.uOrgValue=self.value

        self.bAllWaysOnChange=(kwargs.get('alwaysonchange',0)=='1')
        self.bAddInputField=(kwargs.get('allowtextinput',0)=='1')
        self.bMultiSelect = (kwargs.get('multiselect', 0) == '1')

        if not self.bMultiSelect:
            self.oButtonHeigth=dp(55)
        else:
            self.oButtonHeigth = dp(30)

        self.bStopVarTrigger = True
        self.value=self.UnhideLanguageVars(self.value)

        ''' Show text of language vars '''
        if self.value.startswith('$lvar(') and self.value.endswith(')') and ':::' not in self.value:
            self.value='%s [[%s]]' % (ReplaceVars(self.value),self.value[self.value.find('(')+1:-1])

        if ':::' in self.value:
            aValues=self.value.split(':::')
            self.value=''
            for uValue in aValues:
                if uValue.startswith('$lvar(') and uValue.endswith(')'):
                    self.value+='%s [[%s]]' % (ReplaceVars(uValue),uValue[uValue.find('(')+1:-1])+':::'
                else:
                    self.value+=uValue+':::'
            self.value=self.value[:-3]

        self.bStopVarTrigger = False
        self.iHash = Globals.oNotifications.RegisterNotification(uNotification='on_key',fNotifyFunction=self.ClosePopUpbyESC,uDescription= 'Close Settings Popup',aValueLinks=[{'in':'key','out':'key'}])

    def CreatePopup(self, uValue, pButttonSelect, pTextInputSelect):

        """ create the popup """
        i:int                              = 0
        self.oContent:GridLayout           = GridLayout(cols=1, spacing='5dp')
        self.pButtonSelect:Callable        = pButttonSelect
        oScrollview:ScrollView             = ScrollView( do_scroll_x=False, bar_width='10dp',scroll_type=['bars','content'] )
        oScrollcontent:GridLayout          = GridLayout(cols=1,  spacing='5dp', size_hint=(None, None))
        oScrollcontent.bind(minimum_height = oScrollcontent.setter('height'))
        if Globals.uDeviceOrientation == 'landscape':
            self.popup = Popup(content=self.oContent, title=self.title, size_hint=(0.5, 0.9),  auto_dismiss=False)
        else:
            self.popup = Popup(content=self.oContent, title=self.title, size_hint=(0.9, 0.9),  auto_dismiss=False)

        self.popup.bind(on_dismiss=self.OnClose)
        self.popup.bind(on_open=self.OnOpen)

        #we need to open the popup first to get the metrics
        self.popup.open()
        #Add some space on top
        self.oContent.add_widget(Widget(size_hint_y=None, height=dp(2)))

        # add an inputfield if requested
        if self.bAddInputField:
            self.oTextInput = TextInput(text=uValue, size_hint_y=None, height='30dp',multiline=False, )
            self.oTextInput.bind(on_text_validate=pTextInputSelect)
            self.oContent.add_widget(self.oTextInput)
            self.oContent.add_widget(SettingSpacer())

        # we test if we want to show some special list
        if len(self.options)>0:
            if self.options[0]=='$LANGUAGELIST':
                self.options=GetLanguageList()
                self.oButtonHeigth=dp(30)
            elif self.options[0]=='$GESTURESLIST':
                self.options=GetGestureList()
            elif self.options[0]=='$PAGELIST':
                self.options=GetPageList()
            elif self.options[0]=='$ACTIONLIST':
                self.options=GetActionList()
                self.oButtonHeigth=dp(30)
            elif self.options[0]=='$ACTIONLISTSEND':
                self.options=GetSendActionList()
                self.oButtonHeigth=dp(30)
            elif self.options[0].startswith('$DIRLIST['):
                uPath=self.options[0][9:-1]
                aFiles= cPath(uPath).GetFolderList()
                aRet=[]
                for uFile in aFiles:
                    aRet.append(uFile)
                aRet.sort()
                self.options=aRet
            elif self.options[0].startswith('$FILELIST['):
                uPath=self.options[0][10:-1]
                aFiles= cPath(uPath).GetFileList()
                aRet=[]
                for uFile in aFiles:
                    aRet.append(uFile)
                aRet.sort()
                self.options=aRet
            elif self.options[0].endswith('[]'):
                aRetTmp = Var_GetArray(uVarName = self.options[0] , iLevel = 1, bSort = False )
                aRet = [ReplaceVars('$var('+item+')') for item in aRetTmp]
                # aRet.sort()
                self.options=aRet

        if self.bMultiSelect:
            self.aValues=ToList(uValue)

        uid="Test"

        self.aLabels.clear()
        self.aButtons.clear()
        self.aCheckBoxes.clear()

        for option in self.options:
            if not self.bMultiSelect:
                uState:str = 'down' if option == uValue else 'normal'
                oButton:ToggleButton = ToggleButton(text=option, state=uState, group=uid, size=(self.popup.width, self.oButtonHeigth), size_hint=(None, None),text_size=(self.popup.width, self.oButtonHeigth), valign='middle',halign='center')
                oButton.bind(on_release=pButttonSelect)
                oButton.iIndex = i
                self.aButtons.append(oButton)
                oScrollcontent.add_widget(oButton)
                i=i+1
            else:
                oRow:BoxLayout=BoxLayout(size=(self.popup.width, self.oButtonHeigth), size_hint=(None, None))
                oLabel:Label = Label(text=option, halign="left", valign="middle", size_hint_x=1.0)
                oLabel.bind(size=oLabel.setter("text_size"))
                self.aLabels.append(oLabel)
                oCheck:CheckBox = CheckBox(active=(option in self.aValues), size_hint=(None,1.0))
                oCheck.bind(height=oCheck.setter('width'))
                oCheck.iIndex = i
                self.aCheckBoxes.append(oCheck)
                oSpacer = Widget(size_hint_x=None, width="20dp")
                oRow.add_widget(oLabel)
                oRow.add_widget(oCheck)
                oRow.add_widget(oSpacer)
                oScrollcontent.add_widget(oRow)

        # finally, add a cancel button to return on the previous panel
        oScrollview.add_widget(oScrollcontent)
        self.oContent.add_widget(oScrollview)
        self.oContent.add_widget(SettingSpacer())
        if not self.bMultiSelect:
            self.oButtonCancel = cMultiLineButton(text=ReplaceVars('$lvar(5009)'), size=(self.popup.width, dp(50)),size_hint=(0.9, None), halign='center', valign='middle')
            self.oButtonCancel .bind(on_release=self.popup.dismiss)
            self.oContent.add_widget(self.oButtonCancel)
        else:
            oRow: BoxLayout = BoxLayout(orientation="horizontal",size=(self.popup.width, dp(50)),size_hint=(0.9, None))
            self.oButtonCancel = cMultiLineButton(text=ReplaceVars('$lvar(5009)'),  halign='center', valign='middle')
            self.oButtonCancel.bind(on_release=self.popup.dismiss)
            self.oButtonOK = cMultiLineButton(text=ReplaceVars('$lvar(5008)'), halign='center', valign='middle')
            self.oButtonOK.bind(on_release=self.CreateOptionResultString)
            oRow.add_widget(self.oButtonOK)
            oRow.add_widget(self.oButtonCancel)
            self.oContent.add_widget(oRow)

    # noinspection PyUnusedLocal
    def OnClose(self,oPupup:Popup) -> bool:
        self.bIsOpen = False
        if self.iHash>0:
            Globals.oNotifications.UnRegisterNotification_ByHash(iHash=self.iHash)
            self.iHash=0
        return False

    # noinspection PyUnusedLocal
    def OnOpen(self,oPupup:Popup) -> None:
        self.bIsOpen = True
        return None


    def ClosePopUpbyESC(self,**kwargs):
        if kwargs['key']=='ESC':
            if self.popup:
                    if self.bIsOpen:
                        self.popup.dismiss()
                        return {}
        return kwargs

    def CleanUpLanguageVars(self, uValue:str) -> str:
        """ Hides the added Language string (only the $var will left) """

        if self.bIsLanguageInput:
            if '[[' in uValue and uValue.endswith(']]') and not ':::' in uValue:
                uValue='$lvar(%s)' % (uValue[uValue.find('[[')+2:-2])
            if ':::' in uValue:
                aValues=uValue.split(':::')
                uValue=''
                for uSValue in aValues:
                    if '[[' in uSValue and uSValue.endswith(']]'):
                        uValue+='$lvar(%s)' % (uSValue[uSValue.find('[[')+2:-2])+':::'
                    else:
                        uValue+=uSValue+':::'
                uValue=uValue[:-3]

        return uValue

    # noinspection PyMethodMayBeStatic
    def UnhideLanguageVars(self, uValue:str) -> str:
        """ Show text of language vars """
        if uValue.startswith('$lvar(') and uValue.endswith(')') and not ':::' in uValue:
            return '%s [[%s]]' % (ReplaceVars(uValue),uValue[uValue.find('(')+1:-1])
        return uValue

    def CreateOptionResultString(self,oButton):
        iIndex:int
        oCheckBox: CheckBox
        aResult:List = []
        for iIndex,oCheckBox in enumerate(self.aCheckBoxes):
            if oCheckBox.active:
                aResult.append(self.aLabels[iIndex].text)
        self.text=str(aResult)
        self.pButtonSelect(self)


class SettingScrollOptions(SettingOptions):
    """ Like the kivy options, but with scrollable layout """
    def __init__(self, **kwargs):
        self.bInitComplete=False
        self.oScrollOptionsPopup=ScrollOptionsPopUp(**kwargs)
        super(SettingScrollOptions, self).__init__(**RemoveNoClassArgs(dInArgs=kwargs,oObject=SettingOptions))
        self.bInitComplete=True

    def _create_popup(self, instance) -> None:
        self.oScrollOptionsPopup.CreatePopup(self.value,self._set_option,self.OnTextInput)
        self.popup=self.oScrollOptionsPopup.popup

    def on_value(self, instance, value) -> None:

        if self.oScrollOptionsPopup.bStopVarTrigger:
            return

        if not self.bInitComplete:
            ''' Show text of language vars '''
            self.value=self.oScrollOptionsPopup.UnhideLanguageVars(value)
            return

        value=self.oScrollOptionsPopup.CleanUpLanguageVars(value)

        if (not self.oScrollOptionsPopup.bAllWaysOnChange) and (not self.oScrollOptionsPopup.bNoValueChange):
            super(SettingScrollOptions, self).on_value(instance, value)
            return

        panel=self.panel

        if not isinstance(value, str):
            value = str(value)

        #if self.oScrollOptionsPopup.bAllWaysOnChange and (self.oScrollOptionsPopup.value==value):
        if self.oScrollOptionsPopup.bAllWaysOnChange:
            panel.settings.dispatch('on_config_change',panel.config, self.section, self.key, value)
            # panel.config._do_callbacks(self.section, self.key, value)

        if self.oScrollOptionsPopup.bNoValueChange:
            self.value=self.oScrollOptionsPopup.uOrgValue

    def OnTextInput(self, instance):
        """ called when we have a text input field, and the user made an input """
        instance.text=self.oScrollOptionsPopup.oTextInput.text.strip()
        self._set_option( instance)

