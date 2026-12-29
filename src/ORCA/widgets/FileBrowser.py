# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                         import annotations
from typing                             import TYPE_CHECKING
from typing                             import List
from xml.etree.ElementTree              import Element
from kivy.uix.screenmanager             import FadeTransition
from kivy.logger                        import Logger
from kivy.uix.widget                    import Widget
from ORCA.widgets.core.FileBrowser      import FileBrowser
from ORCA.widgets.base.Base             import cWidgetBase
from ORCA.widgets.base.BaseBase         import cWidgetBaseBase
from ORCA.widgets.base.BaseAction       import cWidgetBaseAction

from ORCA.vars.Replace                  import ReplaceVars
from ORCA.vars.Access                   import SetVar
from ORCA.vars.Access                   import GetVar
from ORCA.utils.XML                     import GetXMLBoolAttribute
from ORCA.utils.XML                     import GetXMLTextAttribute
from ORCA.utils.LogError                import LogError
from ORCA.ui.ShowErrorPopUp             import ShowErrorPopUp
from ORCA.utils.Path                    import cPath
from ORCA.action.Action import cAction
from ORCA.Globals import Globals

if TYPE_CHECKING:
    from ORCA.screen.ScreenPage import cScreenPage

__all__ = ['cWidgetFileBrowser']

class cWidgetFileBrowser(cWidgetBase,cWidgetBaseAction,cWidgetBaseBase):
    """
    WikiDoc:Doc
    WikiDoc:Context:Widgets
    WikiDoc:Page:Widgets-FILEBROWSER
    WikiDoc:TOCTitle:FileBrowser
    = FILEBROWSER =

    The button widget lets the user select a file or folder. The result will be stored in the variable: "filebrowserfile". You should define a standard action which defines what to do, if something has been selected

    The following attributes are additional attributes to common widget attributes
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |type
    |fixed: needs to be "FILEBROWSER". Capital letters!
    |-
    |filebrowserfile
    |The startpath / folder which is select first
    |-
    |actioncancel
    |The action, which is called, when the user presses the cancel button
    |-
    |dirselect
    |Boolean flag, (0/1), if the user can select a folder instead of a file
    |}</div>


    Below you see an example for a filebrowser widget
    <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
    <element name="FileBrowser" type="FILEBROWSER"  dirselect="1" action="Fkt Import_Export" actioncancel="gotosettingspage"/>
    </syntaxhighlight></div>
    WikiDoc:End
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.oPathStart:cPath       = cPath()
        self.uActionNameCancel:str  = ''
        self.bDirSelect:bool        = False

    def InitWidgetFromXml(self,*,oXMLNode:Element,oParentScreenPage:cScreenPage, uAnchor:str) -> bool:
        """ Reads further Widget attributes from a xml node """
        self.oPathStart             = cPath(GetVar(uVarName = 'filebrowserfile'))
        self.uActionNameCancel      = GetXMLTextAttribute(oXMLNode=oXMLNode,uTag='actioncancel',bMandatory=False,vDefault='')
        self.bDirSelect             = GetXMLBoolAttribute(oXMLNode=oXMLNode,uTag='dirselect',   bMandatory=False,bDefault=False)
        return self.ParseXMLBaseNode(oXMLNode,oParentScreenPage , uAnchor)

    def Create(self,oParent:Widget) -> bool:
        """ creates the Widget """
        self.AddArg('select_string',    ReplaceVars('$lvar(563)'))
        self.AddArg('cancel_string',    ReplaceVars('$lvar(5009)'))
        self.AddArg('libraries_string', ReplaceVars('$lvar(5018)'))
        self.AddArg('favorites_string', ReplaceVars('$lvar(5019)'))
        self.AddArg('computer_string',  ReplaceVars('$lvar(5020)'))
        self.AddArg('location_string',  ReplaceVars('$lvar(5021)'))
        self.AddArg('listview_string',  ReplaceVars('$lvar(5022)'))
        self.AddArg('iconview_string',  ReplaceVars('$lvar(5023)'))
        self.AddArg('transition ',      FadeTransition())
        self.AddArg('size_hint',        (1, 1))
        self.AddArg('favorites',        [(str(Globals.oPathRoot), 'ORCA')])
        self.AddArg('show_fileinput',   False)
        self.AddArg('show_filterinput', False)
        self.AddArg('dirselect',        self.bDirSelect)

        if not self.oPathStart.IsEmpty():
           self.AddArg('path',         str(self.oPathStart))

        if self.CreateBase(Parent=oParent, Class=FileBrowser):
            self.oParent.add_widget(self.oObject)
            self.oObject.bind(on_success=self.On_Success,on_canceled=self.On_Canceled)
            return True
        return False


    def On_Success(self, instance:FileBrowser) -> None:
        """ called , when a user makes a selection """
        if len(instance.selection)!=0:
            oItem = cPath(instance.selection[0])
            if self.bDirSelect and not oItem.IsDir():
                return
            SetVar(uVarName = 'filebrowserfile', oVarValue = str(oItem))
            self.On_Button_Up(instance)
            return

    # noinspection PyUnusedLocal
    def On_Canceled(self, instance:FileBrowser) -> None:
        """ called, when the user cancelles """
        if self.uActionNameCancel!='':
            aActions:List[cAction] = Globals.oActions.GetActionList(uActionName = self.uActionNameCancel, bNoCopy = False)
            if aActions:
                Globals.oEvents.ExecuteActions( aActions=aActions,oParentWidget=self)
                Logger.debug (f'TheScreen: Single Tap Action queued for Object {self.uName} [{self.uActionNameCancel}]')
            else:
                ShowErrorPopUp(uTitle='Fatal Error', uMessage=LogError(uMsg='TheScreen: Action Not Found:' + self.uActionNameCancel), bAbort=True)

