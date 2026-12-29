# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.action.Action import cAction
from ORCA.actions.Base          import cEventActionBase
from ORCA.ui.InputKeyboard      import ShowKeyBoard
from ORCA.ui.ProgressBar        import cProgressBar
from ORCA.ui.RaiseQuestion      import ShowQuestionPopUp
from ORCA.utils.LogError        import LogError
from ORCA.utils.wait.StartWait  import StartWait
from ORCA.utils.wait.StopWait   import StopWait
from ORCA.vars.Replace          import ReplaceVars
from ORCA.utils.typeconvert     import ToInt
from ORCA.utils.typeconvert     import ToBool
from ORCA.actions.ReturnCode    import eReturnCode
from ORCA.action.Queue          import RequestFrame

from ORCA.Globals import Globals
__all__ = ['cEventActionsGuiInput']

class cEventActionsGuiInput(cEventActionBase):
    """ Actions Gui Input (inputfields, MessageBoxes, ProgressBars) """
    def __init__(self, oEventDispatcher):
        super(cEventActionsGuiInput, self).__init__(oEventDispatcher)
        self.oQuestionAction  = None
        self.oInputKeyboard   = None

    def ExecuteActionShowProgressBar(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ShowProgressBar
        WikiDoc:TOCTitle:showprogressbar
        = showprogressbar =
        Shows a progressar popup, updates the progressbar value & bar or closes a progressbar popup
        * If title and message are given, it creates a new progressbar.
        * If title is not given, but current is given, it updates the progressbar
        * If title, message and current are not given, the progressbar is closed

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |showprogressbar
        |-
        |title
        |Title of the progressbar-popup
        |-
        |message
        |Message for the progress bar popup
        |-
        |current
        |Current value of the progress bar. Default is 0
        |-
        |max
        |Maximum value of the progress bar (Minimum is always 0)
        |-
        |cmd_type
        |Shows the action for the progressbar: One of 'new', 'close', 'update'
        |-
        |nocancelbutton
        |If the cancelbutton will be shown, otherwise not (default 1)

        |}</div>

        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="Show the popup" string="showprogressbar" title="My Title" message="My Message" max="100" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='ShowProgressBar',oAction=oAction)

        uTitle:str   = ReplaceVars(oAction.dActionPars.get('title',''))
        uMessage:str = ReplaceVars(oAction.dActionPars.get('message',''))
        uCurrent     = ReplaceVars(oAction.dActionPars.get('current','-1'))
        iCurrent:int = ToInt(uCurrent)
        uMax:str     = ReplaceVars(oAction.dActionPars.get('max',''))
        iMax:int     = ToInt(uMax)
        uCmdType     = ReplaceVars(oAction.dActionPars.get('cmd_type',''))
        bNoCancelButton = ToBool(ReplaceVars(oAction.dActionPars.get('nocancelbutton','1')))
        RequestFrame(oAction)


        match uCmdType:
            case 'new':
                oProgressBar=cProgressBar()
                oProgressBar.Show(uTitle=uTitle,uMessage=uMessage,iMax=iMax, bNoCancelButton=bNoCancelButton)
                self.oEventDispatcher.aProgressBars.append(oProgressBar)
                return eReturnCode.Success
            case 'close':
                oProgressBar = self.oEventDispatcher.aProgressBars.pop()
                oProgressBar.ClosePopup()
                return eReturnCode.Success
            case 'update':
                oProgressBar = self.oEventDispatcher.aProgressBars[-1]
                if uTitle != '':
                    oProgressBar.SetTitle(uTitle)
                oProgressBar.Update(iCurrent,uMessage)
                return eReturnCode.Success
            case _:
                LogError(uMsg=f'Action: Showprogressbar Failed, wrong command type: (cmd_type) {uCmdType}')
                return eReturnCode.Error


    def ExecuteActionShowInputField(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ShowInputField
        WikiDoc:TOCTitle:showinputfield
        = showinputfield =
        This action opens a seperate page where the user can input text using the default keyboard. This could be the system software keyboard, an Orca software keyboard or a hardware keyboard. You can specify this in the settings dialog. The result of the input (the string entered) will be stored in a given variable name for usage in other functions.
        It is recommended to used the "TEXTINPUT" widget for user input, instead of calling this action directly

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |showinputfield
        |-
        |varname
        |destination varname for the input
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="Opens a input popup" string="showinputfield" varname="myinput" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        RequestFrame(oAction)
        self.oEventDispatcher.LogAction(uTxt='ShowInputField: DestVar:',oAction=oAction)
        uVarName:str = oAction.dActionPars.get('varname','')
        self.oInputKeyboard = ShowKeyBoard(uDestVar=uVarName,oFktNotify=None)
        return eReturnCode.Nothing

    def ExecuteActionShowQuestion(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ShowQuestion
        WikiDoc:TOCTitle:showquestion
        = showquestion =
        This action open a separate page where the user can answer a question. Can be used to show a popup message as well

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |showquestion
        |-
        |title
        |Title of the question-popup
        |-
        |message
        |Message for the question bar popup (normally the question)
        |-
        |actionyes
        |Name of the action to called, if the user presses the Yes button
        |-
        |actionno
        |Name of the action to called, if the user presses the No button
        |-
        |dontstopqueue
        |Doesn't stop the queue (if set to any value). As standard, the queue will be stopped until the answer to the question has been given.
        |-
        |close
        |Closes the question popup. Use it only, when you used the dontstopqueue flag
        |}</div>

        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="My Question" string="showquestion" title="Mytitle" message="MyMessage" actionyes="myYesAction" actionno="myNoAction"/>
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='ShowQuestion',oAction=oAction)

        oAction.uTitle     = ReplaceVars(oAction.dActionPars.get('title',''))
        oAction.uMessage   = ReplaceVars(oAction.dActionPars.get('message',''))
        oAction.uActionYes = ReplaceVars(oAction.dActionPars.get('actionyes',''))
        oAction.uActionNo  = ReplaceVars(oAction.dActionPars.get('actionno',''))
        uClose:str         = ReplaceVars(oAction.dActionPars.get('close',''))
        uDontStopQueue:str = ReplaceVars(oAction.dActionPars.get('dontstopqueue',''))
        RequestFrame(oAction)

        if uClose:
            if self.oQuestionAction:
                StopWait()
                self.oQuestionAction.oQuestionPopup.ClosePopup()
                return eReturnCode.Nothing
        if uDontStopQueue=='':
            StartWait()
        self.oQuestionAction=oAction
        if oAction.uActionYes=='' and oAction.uActionNo=='':
            self.oQuestionAction.oQuestionPopup=ShowQuestionPopUp(uTitle=oAction.uTitle,uMessage=oAction.uMessage,uSound='message')
        elif oAction.uActionNo=='':
            self.oQuestionAction.oQuestionPopup=ShowQuestionPopUp(uTitle=oAction.uTitle,uMessage = oAction.uMessage,fktYes = self.__fktExecuteActionShowQuestionOption1,uStringYes= '$lvar(5000)',uSound= 'message')
        else:
            self.oQuestionAction.oQuestionPopup=ShowQuestionPopUp(uTitle=oAction.uTitle,uMessage = oAction.uMessage,fktYes = self.__fktExecuteActionShowQuestionOption1, fktNo = self.__fktExecuteActionShowQuestionOption2, uStringYes='$lvar(5001)',uStringNo='$lvar(5002)',uSound= 'message')
        self.oQuestionAction.oQuestionPopup.bPreventCloseOnEscKey=True
        return eReturnCode.Nothing

    # noinspection PyUnusedLocal
    def __fktExecuteActionShowQuestionOption1(self, *largs) -> None:
        StopWait()
        if self.oQuestionAction.uActionYes!='' and self.oQuestionAction.uActionYes!='dummy':
            self.__fktExecuteActionShowQuestionOption(self.oQuestionAction.uActionYes)

    # noinspection PyUnusedLocal
    def __fktExecuteActionShowQuestionOption2(self, *largs) -> None:
        StopWait()
        if self.oQuestionAction.uActionNo!='' and self.oQuestionAction.uActionNo!='dummy':
            self.__fktExecuteActionShowQuestionOption(self.oQuestionAction.uActionNo)

    # noinspection PyMethodMayBeStatic
    def __fktExecuteActionShowQuestionOption(self,uActionName:str) -> None:
        if not uActionName=='':
            aActions = Globals.oEvents.CreateSimpleActionList(aActions=[{'name': 'ShowQuestionTask', 'string': 'call', 'actionname': uActionName}])
            Globals.oEvents.ExecuteActionsNewQueue(aActions=aActions, oParentWidget=None,uQueueName='ShowQuestionOption')

