# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                         import Dict
from typing                         import Union
from copy                           import copy
from kivy.logger                    import Logger

from ORCA.actions.Base              import cEventActionBase
from ORCA.utils.EventResultParser   import cEventScriptResultParser
from ORCA.utils.LogError            import LogError
from ORCA.utils.typeconvert         import DictToUnicode
from ORCA.utils.typeconvert         import ToBool
from ORCA.utils.typeconvert         import ToDic
from ORCA.utils.typeconvert         import ToUnicode
from ORCA.vars.Replace              import ReplaceVars
from ORCA.vars.Access               import SetVar
from ORCA.action.Action import cAction
from ORCA.action.ActionType import eReplaceOption
from ORCA.interfaces.BaseInterface  import cBaseInterFace
from ORCA.interfaces.BaseInterfaceSettings import cBaseInterFaceSettings
from ORCA.scripts.BaseScript import cBaseScript

from ORCA.actions.ReturnCode        import eReturnCode

from ORCA.Globals import Globals

__all__ = ['cEventActionsScriptsAndInterfaces']

class cEventActionsScriptsAndInterfaces(cEventActionBase):
    """ Actions for for Scripts and Interfaces (sendcommand, runscript,...)) """

    def __init__(self, oEventDispatcher):
        # to pass sendcommand actionpars to codeset actionpars
        self.dActionPars:Dict={}
        super(cEventActionsScriptsAndInterfaces, self).__init__(oEventDispatcher)

    def ExecuteActionRegisterScriptGroup(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-RegisterScriptGroup
        WikiDoc:TOCTitle:registerscriptgroup
        = registerscriptgroup =
        Registers a group of scripts.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |registerscriptgroup
        |-
        |groupname
        |Name of the group to register (SYSTEM, TOOLS, KEYHANDLER)
        |-
        |}</div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='RegisterScriptGroup:',oAction=oAction)
        uGroupName:str = oAction.dActionPars.get('groupname','')
        Globals.oScripts.RegisterScriptGroup(uName=uGroupName)
        return eReturnCode.Nothing

    def ExecuteActionRunScript(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-RunScript
        WikiDoc:TOCTitle:runscript
        = runscript =
        Runs a script. Script results will be parsed by the resultparser.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |runscript
        |-
        |scriptname
        |Name of the script to run (without path)
        |-
        |commandparameter
        |Parameters to pass to the script, format (json): '{"arg":"value",...}'
        |-
        |getvar
        |Variable name to parse form result
        |-
        |gdestvar
        |Variable name to parse form result
        |-
        |ldestvar
        |Local destination var for parsed result
        |-
        |parseoption
        |Option, how to parse the result (eg store, json, dict, xml, list, tokenize...)
        |-
        |parseflags
        |Flags for parser
        |-
        |parsetoken
        |tokenize token to use
        |}</div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='RunScript:',oAction=oAction)

        uScriptName:str             = oAction.dActionPars.get('scriptname','')
        dParameters:Dict            = ToDic(ReplaceVars(ToUnicode(oAction.dActionPars.get('commandparameter','{}'))))
        Globals.oEvents.CopyActionPars(dTarget=dParameters, dSource=oAction.dActionPars, enReplaceOption=eReplaceOption.eDoNotReplaceTarget, bIgnoreHiddenWords=True)

        if isinstance(dParameters,dict):
            dParameters['oAction']  = oAction
            dParameters['caller']   = 'action'

            dResponse:Union[Dict,None] = Globals.oScripts.RunScript(uScriptName,**dParameters)
            if dResponse:
                oResultParser:cEventScriptResultParser = cEventScriptResultParser(oAction)
                oResultParser.ParseResult(uResponse=ToUnicode(dResponse), uParseOptions=ToUnicode(oAction.dActionPars))
        else:
            Logger.warning('Can\'t run script, parameter error:'+str(dParameters))
        return eReturnCode.Nothing

    def ExecuteActionAddTrigger(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-AddTrigger
        WikiDoc:TOCTitle:addtrigger
        = addtrigger =
        Registers a trigger to an interface. If the interface supports triggers and support the registered trigger, the action assigned to the trigger, will get called.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |addtrigger
        |-
        |triggername
        |Name of the interfacetrigger to bind
        |-
        |actionname
        |Action to be called, when interfacetrigger happens
        |-
        |retvar
        |Destination variable to return to
        |-
        |getvar
        |Variable to parse: Variable, which get parsed from the trigger result. This could be a codeset code as well. In this case, it needs to start with 'codesetcode:'
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="addtrigger" triggername ="Application.OnVolumeChanged" actionname="trigger_on_kodivolume" getvar="codesetcode:On_Volume_Changed" interface="kodi" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uInterFace:str
        uConfigName:str
        uAction:str
        uRetVar:str

        uAction = ReplaceVars(oAction.dActionPars.get('actionname',''))
        uRetVar = ReplaceVars(oAction.dActionPars.get('retvar',''))
        uInterFace, uConfigName = self.oEventDispatcher.GetTargetInterfaceAndConfig(oAction=oAction)

        if uAction!='' or uRetVar!='':
            self.oEventDispatcher.LogAction(uTxt='Add Trigger', oAction=oAction, uAddText=f' Interface:{uInterFace} Config:{uConfigName}')
        else:
            self.oEventDispatcher.LogAction(uTxt='Del Trigger', oAction=oAction, uAddText=f' Interface:{uInterFace} Config:{uConfigName}')

        oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
        if oInterface:
            if not oInterface.bIsInit:
                oInterface.Init(uInterFace)
            oInterface.AddTrigger(oAction=oAction)
            return eReturnCode.Success
        else:
            LogError(uMsg='Action: Addtrigger: Interface not found:'+uInterFace)
            return eReturnCode.Error

    def ExecuteActionRaiseTrigger(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-RaiseTrigger
        WikiDoc:TOCTitle:raisetrigger
        = raisetrigger =
        Raises a trigger action by the interface, in case the interface couldn't detect it.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |raisetrigger
        |-
        |triggername
        |Name of the interfacetrigger to raise
        |-
        |result
        |the result to be passed to the trigger
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="raisetrigger" triggername ="Application.OnVolumeChanged" result="12" interface="kodi" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uInterFace:str
        uConfigName:str
        uResult:str
        uTrigger: str

        uResult = oAction.dActionPars.get('result','')
        uTrigger = oAction.dActionPars.get('triggername','')

        if uResult and uTrigger:
            uInterFace, uConfigName = self.oEventDispatcher.GetTargetInterfaceAndConfig(oAction=oAction)
            oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
            if oInterface is not None:
                if not oInterface.bIsInit:
                    oInterface.Init(uInterFace)
                oSetting:cBaseInterFaceSettings=oInterface.GetSettingObjectForConfigName(uConfigName=uConfigName)
                if oSetting is not None :
                    uResult=oSetting.GetContextVarComplete(uVarName=uResult)
                    uTrigger = oSetting.GetContextVarComplete(uVarName=uTrigger)
                    oSetting.RaiseTrigger(uTrigger=uTrigger,uResponse=uResult)
                    return eReturnCode.Success
                else:
                    LogError(uMsg='Action: raisetrigger: Configuration not found:'+uConfigName)
                    return eReturnCode.Error
            else:
                LogError(uMsg='Action: raisetrigger: Interface not found:'+uInterFace)
                return eReturnCode.Error


    def ExecuteActionDeleteTrigger(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-DeleteTrigger
        WikiDoc:TOCTitle:deletetrigger
        = deletetrigger =
        Removes a trigger from an interface.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |deletetrigger
        |-
        |triggername
        |Name of the interfacetrigger to remove
        |-
        |actionname
        |Action which jas been registered to the inteferace
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="deletetrigger" triggername ="Application.OnVolumeChanged" actionname="trigger_on_kodivolume" interface="kodi" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uInterFace:str
        uConfigName:str
        # uActionName:str
        # uActionName = ReplaceVars(oAction.dActionPars.get('actionname',''))
        uInterFace, uConfigName = self.oEventDispatcher.GetTargetInterfaceAndConfig(oAction=oAction)

        self.oEventDispatcher.LogAction(uTxt='Del Trigger', oAction=oAction, uAddText=f' Interface:{uInterFace} Config:{uConfigName}')

        oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
        if oInterface:
            if not oInterface.bIsInit:
                oInterface.Init(uInterFace)
            oInterface.DelTrigger(oAction=oAction)
            return eReturnCode.Success
        else:
            LogError(uMsg='Action: Deletetrigger: Interface not found:'+uInterFace)
            return eReturnCode.Error

    def ExecuteActionSendCommand(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-SendCommand
        WikiDoc:TOCTitle:sendcommand
        = sendcommand =
        The core action. This sends a command to an interface. The command parameter are passed to the interface, refer to the interface documentation, which parameters are used.

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |sendcommand
        |-
        |commandname
        |Name of the command to send to the interface
        |-
        |commandparameter
        |additional parameter to pass to interface/codeset
        |-
        |interface
        |Interface to use. If not given, it will be used as given in the following order: widget, anchor, page
        |-
        |configname
        |Configuration to use
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="Send Set Volume Sub" string="sendcommand setvolumesub" commandparameter='{"volumetoset":"$var(volumetoset)"}'/>
        </syntaxhighlight></div>
        WikiDoc:End
        """
        uInterFace:str  = ''
        uConfigName:str = ''
        uCommandName:str

        vCommandParameter:Union[str,Dict] = oAction.dActionPars.get('commandparameter','{}')
        if isinstance(vCommandParameter, str):
            oAction.dCommandParameter  = ToDic(ReplaceVars(vCommandParameter))
        if isinstance(vCommandParameter, dict):
            oAction.dCommandParameter  = ToDic(ReplaceVars(DictToUnicode(vCommandParameter)))

        uCommandName = ReplaceVars(oAction.dActionPars.get('commandname',''))

        try:
            uInterFace, uConfigName = self.oEventDispatcher.GetTargetInterfaceAndConfig(oAction=oAction)

            oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
            if oInterface:
                if not oInterface.bIsInit:
                    oInterface.Init(uInterFace)
                oTmpAction:cAction = copy(oAction)
                oTmpAction.uActionString=ReplaceVars(oTmpAction.uActionString)
                oTmpAction.dActionPars['configname']=uConfigName
                Logger.debug (f'Action: Send Command: {oTmpAction.uActionName} [{uCommandName}] Interface: {uInterFace} Config: {uConfigName}')
                eRet:eReturnCode = oInterface.DoAction(oTmpAction)
                SetVar(uVarName = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = ToUnicode(eRet))
                return eRet
            else:
                if uInterFace!='':
                    SetVar(uVarName = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = '1')
                    LogError(uMsg=f'Action: Send Command failed #1: [{uCommandName}] Interface: {uInterFace} Config: {uConfigName} : Interface not found!')
                else:
                    LogError(uMsg=f'Action: Send Command failed #2: [{uCommandName}]:  No Interface given!')
                return eReturnCode.Error
        except Exception as e:
            SetVar(uVarName = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = '1')
            LogError(uMsg=f'Action: Send Command failed #2: [{uCommandName}] Interface: {uInterFace} Config: {uConfigName}', oException=e)
            return eReturnCode.Error

    # noinspection PyMethodMayBeStatic
    def ExecuteActionDiscover(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-Discover
        WikiDoc:TOCTitle:discover
        = discover =
        Discovers either a device for a configuration / Interface or discovers all. The host name must be "discover" and the device must not have been discovered previously.
        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |discover
        |-
        |interface
        |The name of the interface to discover. Leave empty to discover all
        |-
        |config
        |The name of the config to discover. Only valid if you apply the interface name
        |-
        |gui
        |If set to '1', a message is shown and the DISCOVERFAILED variable will be set to TRUE or FALSE. In this case the LASTERRORCODE is invalid.
         If gui set to 0, a silent discover is performed and the LASTERRORCoDE is set to '0' if successful or '1' if failed.

        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action string="discover" />
        </syntaxhighlight></div>
        WikiDoc:End
        """
        uInterFace:str  = ReplaceVars(oAction.dActionPars.get('interface',''))
        uConfigName:str = ReplaceVars(oAction.dActionPars.get('configname',''))
        bGui:bool       = ToBool(ReplaceVars(oAction.dActionPars.get('gui','0')))
        Logger.debug(f'Action: discover: Interface: {uInterFace} Config: {uConfigName}')
        return Globals.oInterFaces.DiscoverAll(uInterFaceName = uInterFace, uConfigName = uConfigName, bGui = bGui)

    # noinspection PyMethodMayBeStatic
    def ExecuteActionCodeset(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-Codeset
        WikiDoc:TOCTitle:codeset
        = codeset =
        A helper action for interfaces. If an interface supports codesets, then all codeset actions will be executed by this action. The name is mandatory
        Not for public use!
        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |codeset
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action string="codeset" name='left' waitforresponse='0' cmd='Shell' params="input keyevent 21" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uInterFace:str  = ''
        uConfigName:str = ''
        bNoLogOut:bool

        try:
            uInterFace  = oAction.dActionPars.get('interface')
            uConfigName = oAction.dActionPars.get('configname')
            oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
            if oInterface:
                Logger.debug (f'Action: codeset: [{oAction.uActionName}] Interface: {uInterFace} Config: {uConfigName}')
                oSetting:cBaseInterFaceSettings = oInterface.GetSettingObjectForConfigName(uConfigName=uConfigName)
                bNoLogOut=ToBool(oAction.dActionPars.get('nologout','0'))
                for uKey in oAction.dActionPars:
                    oSetting.SetContextVar(uVarName='codesetvar_'+uKey,uVarValue=oAction.dActionPars[uKey])
                eRet:eReturnCode = oInterface.SendCommand(oAction=oAction,oSetting=oSetting,uRetVar=oAction.uRetVar,bNoLogOut=bNoLogOut)
                SetVar(uVarName  = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = ToUnicode(eRet))
                return eRet
        except Exception as e:
            SetVar(uVarName = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = '1')
            LogError(uMsg=f'Action: codeset failed #3: [{oAction.uActionName}] Interface: {uInterFace} Config: {uConfigName}', oException=e)
            return eReturnCode.Error

    def ExecuteActionParseResult(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ParseResult
        WikiDoc:TOCTitle:parseresult
        = ParseResult =

        Parses a string into vars

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |parseresult
        |}</div>
        WikiDoc:End
        """

        uInterFace:str
        uConfigName:str

        try:
            uInterFace  = oAction.dActionPars.get('interface','')
            uConfigName = oAction.dActionPars.get('configname','')
            uResponse   = oAction.dActionPars.get('response','')

            oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
            if oInterface:
                Logger.debug (f'Action: parseresult: [{oAction.uActionName}] Interface: {uInterFace} Config: {uConfigName}')
                oSetting:cBaseInterFaceSettings = oInterface.GetSettingObjectForConfigName(uConfigName=uConfigName)
                uResponse =  oSetting.GetContextVarComplete(uVarName=uResponse)
                oSetting.oInterFace.ParseResult(oAction, uResponse, oSetting)
                return eReturnCode.Success
        except Exception as e:
            SetVar(uVarName = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = '1')
            LogError(uMsg=f'Action: parse result failed: [{uResponse}] Interface: {uInterFace} Config: {uConfigName}', oException=e)
            return eReturnCode.Error

        return eReturnCode.Nothing

    def ExecuteActionPauseInterFace(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-PauseInterface
        WikiDoc:TOCTitle:PauseInterface
        = PauseInterFace =

        Pauses / Sleeps an interface

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |interface
        |Interface to use.
        |-
        |configname
        |Configuration to use
        |-
        |force
        |Forces a pause, even if the interface is not connected
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="pauseinterface" interface="kodi" configname="main" force="false"/>
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfInterFace(oAction=oAction,uStatusAction="PAUSE")

    def ExecuteActionResumeInterFace(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ResumeInterface
        WikiDoc:TOCTitle:ResumeInterface
        = ResumeInterFace =

        Resumes an interface

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |interface
        |Interface to use.
        |-
        |configname
        |Configuration to use
        |-
        |force
        |Forces a Resume, even if the interface is connected
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="resumeinterface" interface="kodi" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfInterFace(oAction=oAction,uStatusAction="RESUME")

    def ExecuteActionRestoreInterFace(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-RestoreInterface
        WikiDoc:TOCTitle:RestoreInterface
        = RestoreInterFace =

        Restores an interface: Usual a combination of OnPause and OnResesume, but could be something more specific

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |interface
        |Interface to use.
        |-
        |configname
        |Configuration to use
        |-
        |force
        |Forces a resume, even if the interface is not connected
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="restoreinterface" interface="kodi" configname="main" force="false"/>
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfInterFace(oAction=oAction,uStatusAction="RESTORE")

    def ExecuteActionDeInitInterFace(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-DeInitInterface
        WikiDoc:TOCTitle:DeInitInterface
        = DeInitInterFace =

        De-Initializes an interface: Usual done by the system at programm end

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |interface
        |Interface to use.
        |-
        |configname
        |Configuration to use
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="deinitinterface" interface="kodi" configname="main"/>
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfInterFace(oAction=oAction,uStatusAction="DEINIT")


    def SUB_ActionSetStatusOfInterFace(self,oAction:cAction, uStatusAction:str) -> eReturnCode:

        uInterFace: str
        uConfigName: str
        uForce: str
        bForce: bool

        try:
            uInterFace = oAction.dActionPars.get('interface', '')
            uConfigName = oAction.dActionPars.get('configname', '')
            uForce = oAction.dActionPars.get('force', 'false')

            uInterFace = ReplaceVars(uInterFace)
            uConfigName = ReplaceVars(uConfigName)
            bForce = ToBool(ReplaceVars(uForce))

            oInterface:cBaseInterFace = Globals.oInterFaces.GetInterface(uInterFace)
            if oInterface is not None:
                oSetting:cBaseInterFaceSettings=oInterface.GetSettingObjectForConfigName(uConfigName=uConfigName)
                if oSetting is not None:
                    match uStatusAction.upper():
                        case "PAUSE":
                            oSetting.OnRestore(bForce=bForce)
                        case "RESUME":
                            oSetting.OnResume(bForce=bForce)
                        case "RESTORE":
                            oSetting.OnRestore(bForce=bForce)
                        case "DEINIT":
                            oSetting.DeInit()
                        case _:
                            raise Exception(f'Interface: {uInterFace} Config: {uConfigName} Wrong Action')
                    return eReturnCode.Success
            raise Exception(f'Interface: {uInterFace} Config: {uConfigName} Error occured')
        except Exception as e:
            SetVar(uVarName = 'INTERFACEERRORCODE_'+uInterFace+'_'+uConfigName, oVarValue = '1')
            LogError(uMsg=f'Action: {uStatusAction}InterFace: Interface: {uInterFace} Config: {uConfigName}', oException=e)
            return eReturnCode.Error

    def ExecuteActionPauseScript(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-PauseScript
        WikiDoc:TOCTitle:PauseScript
        = PauseScript =

        Pauses / Sleeps a script

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |script
        |Script to use.
        |-
        |configname
        |Configuration to use
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="pausescript" script="myscript" configname="main"/>
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfScript(oAction=oAction,uStatusAction="PAUSE")

    def ExecuteActionResumeScript(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ResumeScript
        WikiDoc:TOCTitle:ResumeScript
        = ResumeScript =

        Resumes a Script

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |script
        |Script to use.
        |-
        |configname
        |Configuration to use
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="resumescript" script="myscript" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfScript(oAction=oAction, uStatusAction="RESUME")

    def ExecuteActionRestoreScript(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-RestoreScript
        WikiDoc:TOCTitle:RestoreScript
        = RestoreScript =

        Restores a script: Usual a combination of OnPause and OnResesume, but could be something more specific

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |script
        |Script to use.
        |-
        |configname
        |Configuration to use
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="restorescript" script="myscript" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfScript(oAction=oAction, uStatusAction="RESTORE")

    def ExecuteActionDeInitScript(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-DeInitScript
        WikiDoc:TOCTitle:DeInitScript
        = DeInitScript =

        DeInitializes a script: Usual done by the system at programm end

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |script
        |Script to use.
        |-
        |configname
        |Configuration to use
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="deinitscript" script="myscript" configname="main" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        return self.SUB_ActionSetStatusOfScript(oAction=oAction, uStatusAction="DEINIT")


    def SUB_ActionSetStatusOfScript(self,oAction:cAction, uStatusAction:str) -> eReturnCode:

        uScript: str
        uConfigName: str
        uForce: str
        bForce: bool

        try:
            uScript = oAction.dActionPars.get('script', '')
            uConfigName = oAction.dActionPars.get('configname', '')
            uForce = oAction.dActionPars.get('force', 'false')

            uScript = ReplaceVars(uScript)
            uConfigName = ReplaceVars(uConfigName)
            bForce = ToBool(ReplaceVars(uForce))

            oScript:cBaseScript = Globals.oScripts.GetScript(uScript)
            if oScript is not None:
                match uStatusAction.upper():
                    case "PAUSE":
                        oScript.OnRestore(bForce=bForce)
                    case "RESUME":
                        oScript.OnResume(bForce=bForce)
                    case "RESTORE":
                        oScript.OnRestore(bForce=bForce)
                    case "DEINIT":
                        oScript.DeInit()
                    case _:
                        raise Exception(f'Script: {uScript} Config: {uConfigName} Wrong Action')
                return eReturnCode.Success
            raise Exception(f'Script: {uScript} Config: {uConfigName} Error occured')
        except Exception as e:
            SetVar(uVarName = 'SCRIPTERRORCODE_'+uScript+'_'+uConfigName, oVarValue = '1')
            LogError(uMsg=f'Action: {uStatusAction}Script: Script: {uScript} Config: {uConfigName}', oException=e)
            return eReturnCode.Error

    def ExecuteActionRegisterInterfaces(self,oAction:cAction) -> eReturnCode:
        """
        registerinterfaces:
            Register all used interfaces
            Parameter:
            interfacename: name of interface to register. If not given, then all interfaces will be registered
        """

        self.oEventDispatcher.LogAction(uTxt='RegisterInterfaces',oAction=oAction)
        uInterfaceName:str = oAction.dActionPars.get('interfacename','')
        Globals.oTheScreen.RegisterInterFaces(uInterFaceName=uInterfaceName)
        return eReturnCode.Nothing


