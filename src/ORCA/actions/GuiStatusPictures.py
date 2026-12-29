# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.vars.Replace          import ReplaceVars
from ORCA.actions.Base          import cEventActionBase
from ORCA.action.Action import cAction
from ORCA.actions.ReturnCode    import eReturnCode
from ORCA.action.Queue          import RequestFrame

from ORCA.Globals import Globals
__all__ = ['cEventActionsGuiStatusPictures']

class cEventActionsGuiStatusPictures(cEventActionBase):
    """ Actions for showing gui flags (busy, interface active, ...) """
    def ExecuteActionSetTransmitterPicture(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-SetTransmitterPicture
        WikiDoc:TOCTitle:settransmitterpicture
        = settransmitterpicture =
        Sets the picture to activated while a interface is active. Good for indicating transmit status. By default it will be set in the appstart actions, so it will be used as a default for all pages. Otherwise you can set it for each page individually by setting it in the pagestartactions, or even change it as part of a button action. To avoid, that the picture will be shown right from the start, you should disable it in your widget definition.
        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |settransmitterpicture
        |-
        |picturename
        |Name of the picture to show
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="settransmitterpicture" picturename="Picture Transmit" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uPictureName:str = ReplaceVars(oAction.dActionPars.get('picturename',''))
        self.oEventDispatcher.LogAction(uTxt='SetTransmitterPicture',oAction=oAction)
        if oAction.oParentWidget is not None:
            oAction.oParentWidget.oParentScreenPage.SetTransmitterPicture(uTransmitterPictureName=uPictureName)
        else:
            Globals.oTheScreen.uDefaultTransmitterPictureName = uPictureName
        return eReturnCode.Nothing

    def ExecuteActionSetWaitPicture(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-SetWaitPicture
        WikiDoc:TOCTitle:setwaitpicture
        = setwaitpicture =
        Sets the picture to activated while an internal step blocks the app (eg. Creation of a page). Good for indicating a wait status. It will be set as default in the appstart actions, so it will be used as a default for all pages. Otherwise you can set it for each page individually by setting it in the pagestartactions, or even change it as part of a button action.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |setwaitpicture
        |-
        |picturename
        |Name of the picture to show
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="setwaitpicture" picturename="Picture Wait" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uPictureName:str = ReplaceVars(oAction.dActionPars.get('picturename',''))
        self.oEventDispatcher.LogAction(uTxt='SetWaitPicture',oAction=oAction)
        if oAction.oParentWidget is not None:
            oAction.oParentWidget.oParentScreenPage.SetWaitPicture(uWaitPictureName=uPictureName)
        else:
            Globals.oTheScreen.uDefaultWaitPictureName= uPictureName
        return eReturnCode.Nothing

    def ExecuteActionEnableTransmitterPicture(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-EnableTransmitterPicture
        WikiDoc:TOCTitle:enabletransmitterpicture
        = enabletransmitterpicture =
        Shows the Transmitterpicture. ORCA shows the transmitterpicture by default, if a command if send to an interface. There is no need to call it manually, but you can do so if required.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |enabletransmitterpicture
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="enabletransmitterpicture" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='EnableTransmitterPicture',oAction=oAction)
        RequestFrame(oAction)
        if Globals.oTheScreen.oCurrentPage is not None:
            if Globals.oTheScreen.oCurrentPage.oWidgetPictureTransmit is not None:
                Globals.oTheScreen.oCurrentPage.oWidgetPictureTransmit.EnableWidget(bEnable=True)
        return eReturnCode.Nothing

    def ExecuteActionDisableTransmitterPicture(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-DisableTransmitterPicture
        WikiDoc:TOCTitle:disabletransmitterpicture
        = disabletransmitterpicture =
        Hides the Transmitterpicture. ORCA hides the transmitterpicture by default, after a command has been send to an interface. There is no need to call it manually, but you can do so if required.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |disabletransmitterpicture
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="disabletransmitterpicture" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        RequestFrame(oAction)
        self.oEventDispatcher.LogAction(uTxt='DisableTransmitterPicture',oAction=oAction)
        if Globals.oTheScreen.oCurrentPage is not None:
            if Globals.oTheScreen.oCurrentPage.oWidgetPictureTransmit is not None:
                Globals.oTheScreen.oCurrentPage.oWidgetPictureTransmit.EnableWidget(bEnable=False)
        return eReturnCode.Nothing

    def ExecuteActionEnableWaitPicture(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-EnableWaitPicture
        WikiDoc:TOCTitle:enablewaitpicture
        = enablewaitpicture =
        Shows the wait picture.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |enablewaitpicture
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="enablewaitpicture" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='EnableWaitPicture',oAction=oAction)
        RequestFrame(oAction)
        if Globals.oTheScreen.oCurrentPage is not None:
            if Globals.oTheScreen.oCurrentPage.oWidgetPictureWait is not None:
                Globals.oTheScreen.oCurrentPage.oWidgetPictureWait.EnableWidget(bEnable=True)
        return eReturnCode.Nothing

    def ExecuteActionDisableWaitPicture(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-DisableWaitPicture
        WikiDoc:TOCTitle:disablewaitpicture
        = disablewaitpicture =
        Hides the wait picture.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |disablewaitpicture
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="disablewaitpicture" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='DisableWaitPicture',oAction=oAction)
        RequestFrame(oAction)
        if Globals.oTheScreen.oCurrentPage is not None:
            if Globals.oTheScreen.oCurrentPage.oWidgetPictureWait is not None:
                Globals.oTheScreen.oCurrentPage.oWidgetPictureWait.EnableWidget(bEnable=False)
        return eReturnCode.Nothing

