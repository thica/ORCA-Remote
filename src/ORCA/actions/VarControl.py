# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                import Logger
from typing                     import List
from typing                     import Dict
from typing                     import Union

from ORCA.utils.Cookies import Var_Load
from ORCA.utils.Cookies import Var_Save
from ORCA.actions.Base          import cEventActionBase
from ORCA.utils.LogError        import LogError
from ORCA.utils.typeconvert     import ToInt
from ORCA.vars.Access           import DelVar
from ORCA.vars.Access           import GetVar
from ORCA.vars.Access           import SetVar
from ORCA.vars.Access           import ExistVar
from ORCA.vars.Actions          import Var_Concatenate
from ORCA.vars.Actions          import Var_Decrease
from ORCA.vars.Actions          import Var_DelArray
from ORCA.vars.Actions          import Var_Divide
from ORCA.vars.Actions          import Var_Find
from ORCA.vars.Actions          import Var_Format
from ORCA.vars.Actions          import Var_FromVar
from ORCA.vars.Actions          import Var_GetArray
from ORCA.vars.Actions          import Var_GetArrayEx
from ORCA.vars.Actions          import Var_Hex2Int
from ORCA.vars.Actions          import Var_HexStringToString
from ORCA.vars.Actions          import Var_Increase
from ORCA.vars.Actions          import Var_Invert
from ORCA.vars.Actions          import Var_Len
from ORCA.vars.Actions          import Var_LoadFile
from ORCA.vars.Actions          import Var_LowerCase
from ORCA.vars.Actions          import Var_Multiply
from ORCA.vars.Actions          import Var_Part
from ORCA.vars.Actions          import Var_Power
from ORCA.vars.Actions          import Var_Round
from ORCA.vars.Actions          import Var_StringToHexString
from ORCA.vars.Actions          import Var_StringToTime
from ORCA.vars.Actions          import Var_ToVar
from ORCA.vars.Actions          import Var_ToArray
from ORCA.vars.Actions          import Var_Regex_sub
from ORCA.vars.Actions          import Var_Trim
from ORCA.vars.Actions          import Var_UpperCase
from ORCA.vars.Helpers          import Find_nth_Character
from ORCA.vars.Links            import DelVarLink
from ORCA.vars.Links            import SetVarLink
from ORCA.vars.Replace          import ReplaceVars
from ORCA.action.Action         import cAction
from ORCA.definition.Definition import cDefinition
from ORCA.actions.ReturnCode    import eReturnCode
from ORCA.action.Queue          import GetActiveQueue
from ORCA.utils.typeconvert     import ToInt
from ORCA.utils.typeconvert     import ToBool
from ORCA.utils.typeconvert     import ToFloat

from ORCA.Globals import Globals

__all__ = ['cEventActionsVarControl']

class cEventActionsVarControl(cEventActionBase):
    """ Actions for manipulating vars """

    def ExecuteActionSetVar(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-SetVar
        WikiDoc:TOCTitle:setvar
        = setvar =
        Simple: sets a variable name to a given value. The value can be either a constant or value of another variable

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |setvar
        |-
        |varname
        |Variable name to change its value
        |-
        |varvalue
        |Value to set
        |-
        |varcontext
        |Optional:Context of the variable. Makes a variable local to the context
        |-
        |target
        |Optional: must be "global" (default if no context is given) or "local" if you want to set the var within the context.
        |}</div>

        You can use the short form as well:
        "setvar varname=varvalue"

        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="setvar" varname="POWERSTATUS_kodi" varvalue="OFF" />
        <action name="" string="setvar POWERSTATUS_kodi=OFF" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='SetVar',oAction=oAction)

        uVarName:str    = ReplaceVars(oAction.dActionPars.get('varname',''))
        uVarValue:str   = ReplaceVars(oAction.dActionPars.get('varvalue',''))
        uVarContext:str = ReplaceVars(oAction.dActionPars.get('varcontext',''))
        uVarTarget:str  = ReplaceVars(oAction.dActionPars.get('target',''))

        if uVarContext:
            if '$cvar(' in uVarValue:
                uVarValue = ReplaceVars(uVarValue, uVarContext)

            match uVarTarget:
                case 'local':
                    SetVar(uVarName=uVarName, oVarValue=uVarValue, uContext=uVarContext)
                case 'global' | '':
                    SetVar(uVarName=uVarName, oVarValue=uVarValue)
                case _:
                    SetVar(uVarName=uVarName, oVarValue=uVarValue, uContext=uVarContext)
        else:
            SetVar(uVarName=uVarName, oVarValue=uVarValue)

        return eReturnCode.Nothing

    def ExecuteActionSetCVar(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-SetCVar
        WikiDoc:TOCTitle:setcvar
        = setvar =
        Simple: sets a context variable name to a given value. The value can be either a constant or value of another variable. This is just a shortage, as it add the parameter "local" and then calls setvsar

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |setcvar
        |-
        |varname
        |Variable name to change its value
        |-
        |varvalue
        |Value to set
        |-
        |varcontext
        |Optinal:Context of the variable. Makes a variable local to the context
        |}</div>

        You can use the short form as well:
        "setcvar varname=varvalue"

        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="setvar" varname="POWERSTATUS_kodi" varvalue="OFF" />
        <action name="" string="setvar POWERSTATUS_kodi=OFF" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-SetVar
        WikiDoc:TOCTitle:setvar
        = setvar =
        Simple: sets a variable name to a given value. The value can be either a constant or value of another variable

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |setcvar
        |-
        |varname
        |Variable name to change its value
        |-
        |varvalue
        |Value to set
        |-
        |varcontext
        |Optional:Context of the variable. Makes a variable local to the context
        |-
        |target
        |Optional: must be "global" (default if no context is given) or "local" if you want to set the var within the context.
        |}</div>

        You can use the short form as well:
        "setvar varname=varvalue"

        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="setvar" varname="POWERSTATUS_kodi" varvalue="OFF" />
        <action name="" string="setvar POWERSTATUS_kodi=OFF" />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='SetCVar',oAction=oAction)

        uVarName:str    = ReplaceVars(oAction.dActionPars.get('varname',''))
        uVarValue:str   = ReplaceVars(oAction.dActionPars.get('varvalue',''))
        uVarContext:str = ReplaceVars(oAction.dActionPars.get('varcontext',''))

        if uVarContext:
            if '$cvar(' in uVarValue:
                uVarValue = ReplaceVars(uVarValue, uVarContext)

        SetVar(uVarName=uVarName, oVarValue=uVarValue, uContext=uVarContext)
        return eReturnCode.Nothing




    def ExecuteActionSetDefinitionVar(self,oAction:cAction) -> eReturnCode:

        """
        setdefinitionvar:
            sets a definition variable with a value
            Parameter:
            varname:  variable to use
            varvalue: value to set
            definitionname: Name of the definition
        """

        uVarName:str        = ReplaceVars(oAction.dActionPars.get('varname',''))
        uVarValue:str       = ReplaceVars(oAction.dActionPars.get('varvalue',''))
        uDefinitionName:str = ReplaceVars(oAction.dActionPars.get('definitionname',''))
        oDef:cDefinition

        self.oEventDispatcher.LogAction(uTxt='SetDefinitionVar',oAction=oAction)
        if uDefinitionName=='':
            oDef=Globals.oDefinitions[0]
        else:
            oDef=Globals.oDefinitions[uDefinitionName]
        if oDef:
            if uVarValue!='':
                oDef.oDefinitionVars[uVarName]=uVarValue
            else:
                if uVarName in oDef.oDefinitionVars:
                    del oDef.oDefinitionVars[uVarName]
            return eReturnCode.Nothing
        else:
            LogError(uMsg='Action: SetDefinitionVar: Can\'t find definition:'+uDefinitionName )
        return eReturnCode.Error

    def ExecuteActionModifyVar(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ModifyVar
        WikiDoc:TOCTitle:modifyvar
        = modifyvar =
        Modifies an existing variable. This is an inplace modification, so the given variable will be changed: a=fkt(a). If you need something like a=fkt(b), you need to copy the variable using setvar prior using this functions.
        "Increase" and "decrease" works on  numeric variables only. "Invert" works on numeric (0/1) or on string variables (True/False).
        "Lowercase","Uppercase","Trim" works on string variables
        "Concatenate" , "Getpart", "Format" works on all variable types
        "Getlen" and "Find" are the only sub action, that will not modify the var, it will return the result in a different var
        "Load" and "Save" are options to create persistent variables. You can sav a variable value and reload the value at the next application start.
        Some note on "Getpart", which is to extract a part of string from a string. It follows python rules (eg.: string[start:end]) where start or end could be empty
        "Fromvar" converts a variable name into its variable value.
        "Exists" checks if the variable exist or if a function name with the variable name exists

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |modifyvar
        |-
        |varname
        |Variable to use/modify
        |-
        |parameter1
        |First parameter for operator
        |-
        |parameter2
        |Second parameter for operator
        |-
        |Operator
        |Operator for the command. Use one of the following keywords
        * "increase"
        * "decrease"
        * "multiply"
        * "divide"
        * "invert"
        * "lowercase"
        * "uppercase"
        * "trim"
        * "concatenate"
        * "getpart"
        * "format"
        * "totime"
        * "getlen"
        * "find"
        * "power"
        * "save"
        * "load"
        * "delete"
        * "round"
        * "fromvar"
        * "hex2int"
        * "hexstringtostring"
        * "stringtohexstring"
        * "loadfile"
        * "tovar"
        * "addtoarray"
        * "removefromarray"
        * "converttoarray"
        * "regex_sub"
        * "exists"
        |}</div>

        Remarks on some operators

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Operator
        ! align="left" | Parameter1
        ! align="left" | Parameter2
        |-
        |increase
        |The delta value (like a=a+x)
        |Optional: The upper limit
        |-
        |decrease
        |The delta value (like a=a-x)
        |Optional: The lower limit
        |-
        |multiply
        |The Multiplier (like a=a*x)
        |
        |-
        |devide
        |The Devidor (like a=a/x)
        |
        |-
        |power
        |The power (like a=a^x)
        |
        |-
        |concatenate
        |The string / stringvar to add (like a=a+"mystring")
        |
        |-
        |getpart
        |The start position
        |The end position
        |-
        |fromvar (gets the variable content from a variable name given in a variable)
        |The context of the var
        |
        |-
        |delete either deletes a single var or an array if the var name ends with []
        |
        |
        |-
        |tovar (assigns a variable name to a new variable without variable replacement)
        |newvarname: the new var name, where the var name should be assigned to
        |
        |-
        |format
        |The format string, following the python string.format syntax
        e.g.: "(int)FFFF00{0:0>2x}"
        Prefix (hms): the value is in seconds, the format gets {0} total hours, {1} minutes, {2} seconds, {3} days, {4} hours of the day (0-23)
        e.g.: "(hms){0}:{1:02}:{2:02}" formats 75 as 0:01:15, "(hms){3}d {4:02}:{1:02}:{2:02}" formats 93785 as 1d 02:03:05
        |
        |totime
        |The format string for the python datetime.datetime.strptime function
        e.g.: "%Y-%m-%dT%H:%M:%SZ"
        | Time offset (milliseconds of no unit given)
        |-
        |round
        |The rounding position (eg 0=round to int)
        |
        |-
        |getlen
        |the destination var for the length
        |
        |-
        |save
        |A prefix for the cookie name
        |
        |-
        |load
        |A prefix for the cookie name
        |The default value, if no save value is available
        |-
        |loadfile
        |The filename, from which the content should be loaded into the var
        |The default value, if no save value is available
        |-
        |addtoarray
        |The var value to be added. The new index is the highest index + 1 (1 for an empty array). Arrays with non numeric indices are not supported and remain unchanged
        |Boolean, if 1, than only add, if value is not already in array
        |-
        |removefromarray
        |The var value to be removed. Sub elements like myarray[1]_name are not compared and not removed
        |
        |-
        |converttoarray
        |The seperator for the array values
        |
        |-
        |regex_sub
        |The regex string to apply to the var, for substitution
        |The substitute string
        |-
        |exist
        |The var name to return, if the var exists (0/1)
        |
        |}</div>

        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="modifyvar" varname="DIMVALUE" operator="divide" parameter1="6.25"/>
        </syntaxhighlight></div>
        WikiDoc:End
        """

        uVarName:str       = ReplaceVars(oAction.dActionPars.get('varname',''))
        uParameter1:str    = oAction.dActionPars.get('parameter1','')
        uParameter2:str    = oAction.dActionPars.get('parameter2','')
        uOperator:str      = ReplaceVars(oAction.dActionPars.get('operator',''))
        uContext:str       = oAction.dActionPars.get('varcontext','')
        uTarget:str        = oAction.dActionPars.get('target','')
        bNoVarDetails:bool = False
        iLevel:int
        iMax:int
        uIndex:str
        uOldVar:str
        uVarName:str
        uValue:str
        uNewVarName:str
        uTmp:str
        iPos:int

        if uContext:
            if uTarget=='local':
                uVarName=uContext+uVarName

        match uOperator:
            case 'increase':    Var_Increase(uVarName = uVarName,uStep = ReplaceVars(uParameter1), uMax = ReplaceVars(uParameter2))
            case 'decrease':    Var_Decrease(uVarName = uVarName,uStep = ReplaceVars(uParameter1), uMin = ReplaceVars(uParameter2))
            case 'multiply':    Var_Multiply(uVarName = uVarName, uFactor = ReplaceVars(uParameter1))
            case 'divide':      Var_Divide(uVarName = uVarName, uDivisor =  ReplaceVars(uParameter1))
            case 'power':       Var_Power(uVarName = uVarName, uPower = ReplaceVars(uParameter1))
            case 'invert':      Var_Invert(uVarName = uVarName)
            case 'round':       Var_Round(uVarName = uVarName, uPos = uParameter1)
            case 'lowercase':   Var_LowerCase(uVarName = uVarName)
            case 'uppercase':   Var_UpperCase(uVarName = uVarName)
            case 'trim':        Var_Trim(uVarName = uVarName)
            case 'concatenate': Var_Concatenate(uVarName = uVarName,uAddVar = ReplaceVars(uParameter1))
            case 'getpart':     Var_Part(uVarName = uVarName,uStart = uParameter1, uEnd = uParameter2)
            case 'getlen':      Var_Len(uVarName = uVarName,uDestVar = uParameter1)
            case 'find':        Var_Find(uVarName = uVarName,uFindVar = uParameter1, uDestVar = uParameter2)
            case 'format':      Var_Format(uVarName = uVarName,uFormat = uParameter1)
            case 'hex2int':     Var_Hex2Int(uVarName = uVarName)
            case 'hexstringtostring': Var_HexStringToString(uVarName = uVarName)
            case  'totime':     Var_StringToTime(uVarName = uVarName,uFormat=ReplaceVars(uParameter1),uGap=ReplaceVars(uParameter2))
            case 'stringtohexstring': Var_StringToHexString(uVarName = uVarName)
            case 'load':        Var_Load(uVarName=uVarName, uDefault=ReplaceVars(uParameter1),uPrefix=ReplaceVars(uParameter2))
            case 'save':        Var_Save(uVarName=uVarName,uPrefix=ReplaceVars(uParameter1))
            case 'converttoarray': Var_ToArray(uVarName = uVarName,uSeparator = ReplaceVars(uParameter1))
            case 'regex_sub':   Var_Regex_sub(uVarName=uVarName, uFormat=ReplaceVars(uParameter1), uReplace=ReplaceVars(uParameter2))
            case 'delete':
                if uVarName.endswith('[]'):
                    Var_DelArray(uVarName = uVarName)
                else:
                    DelVar(uVarName = uVarName)
            case 'fromvar':
                uOldVar=GetVar(uVarName = uVarName)
                Var_FromVar(uVarName = uVarName, uContext = ReplaceVars(uParameter1))
                Logger.debug('FromVar: '+uVarName+'='+GetVar(uVarName = uVarName)+ ' ['+uOldVar+']')
            case 'tovar':
                uVarName = oAction.dActionPars.get('varname','')
                Var_ToVar(uVarName = uVarName, uNewVarName = uParameter1)
                Logger.debug('ToVar: '+uVarName+'='+uParameter1)
            case 'addtoarray':
                iLevel = uVarName.count('[')
                uValue = ReplaceVars(uParameter1)
                if uParameter2=='1':
                    for uTmp, uIndex in Var_GetArrayEx(uVarName = uVarName, iLevel = iLevel):
                        # only direct elements, no sub elements like myarray[1]_name or myarray[1][2]
                        if uTmp == f'{uVarName[:-1]}{uIndex}]' and GetVar(uVarName = uTmp)==uValue:
                            return eReturnCode.Nothing

                iMax = 0
                for uTmp, uIndex in Var_GetArrayEx(uVarName = uVarName, iLevel = iLevel, bSort = False):
                    if not uIndex.isdecimal():
                        LogError(uMsg=f'Action: ModifyVar: addtoarray: Array contains non numeric indices, value not added: {uTmp}')
                        return eReturnCode.Error
                    iMax = max(iMax, int(uIndex))

                uNewVarName = f'{uVarName[:-2]}[{iMax+1}]'
                SetVar(uVarName = uNewVarName, oVarValue = uValue)
                Logger.debug('addtoarray:'+uNewVarName+'='+uValue)
            case 'removefromarray':
                iLevel = uVarName.count('[')
                uValue = ReplaceVars(uParameter1)
                for uTmp, uIndex in Var_GetArrayEx(uVarName = uVarName, iLevel = iLevel):
                    # only direct elements, no sub elements like myarray[1]_name or myarray[1][2]
                    if uTmp == f'{uVarName[:-1]}{uIndex}]' and GetVar(uVarName = uTmp)==uValue:
                        DelVar(uVarName = uTmp)
            case 'loadfile':
                Var_LoadFile(uVarName = uVarName,uFileName = ReplaceVars(uParameter1))
                bNoVarDetails = True
            case 'exists':
                if ExistVar(uVarName) or uVarName in Globals.oActions.dActionsCommands:
                    SetVar(uParameter1,'1')
                else:
                    SetVar(uParameter1, '0')
                bNoVarDetails = True
            case _:
                LogError(uMsg='Action: ModifyVar: Wrong modifier:'+uOperator )
                return eReturnCode.Error

        if bNoVarDetails:
            self.oEventDispatcher.LogAction(uTxt='ModifyVar',oAction=oAction)
        else:
            self.oEventDispatcher.LogAction(uTxt='ModifyVar',oAction=oAction,uAddText='Result:'+GetVar(uVarName = uVarName))

        return eReturnCode.Nothing

    def ExecuteActionAddVarLink(self,oAction:cAction) -> eReturnCode:

        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-AddVarLink
        WikiDoc:TOCTitle:addvarlink
        = addvarlink =
        Defines an action to execute, if a specific variable will be changed

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |addvarlink
        |-
        |varname
        |Name of the variable where the trigger should be added
        |-
        |linktype
        |linktype: type of the trigger
        can be
        * 'widget': adds an "updatewidget" trigger
        * 'call": adds a "call" trigger
        * 'action': adds an action trigger
        |-
        |widgetname
        |Name of the widget to update, if linktype = 'widget'
        |-
        |actionname
        |Name of the function to call, if linktype = 'call'
        |-
        |parameters
        |Action Parameter in the format [{"parameter":"value",......},{....}] , if linktype = 'action'
        |-
        |delete
        |deletes the varlink if set to anything not empty
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="" string="addvarlink" varname="ENDLESSKNOB_direction" linktype="widget" widgetname="Knob Endless Textdirection" />
        <action name="" string="addvarlink" varname="$dvar(definition_alias_mediaplayer_template)_CMD_NUMBERPADBUTTON[11]"  linktype="action" parameters='{"string":"setwidgetattribut","widgetname":"Button Number +@Page_Device_$dvar(definition_alias_mediaplayer_template)","attributename":"action","attributevalue":"$var($dvar(definition_alias_mediaplayer_template)_CMD_NUMBERPADBUTTON[11])"}' />
        </syntaxhighlight></div>
        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='AddVarLink',oAction=oAction)

        uLinkType:str      = oAction.dActionPars.get('linktype','')
        uVarName:str       = ReplaceVars(oAction.dActionPars.get('varname',''))
        uDelete:str        = ReplaceVars(oAction.dActionPars.get('delete',''))
        uActionName:str
        uWidgetName:str
        vCmd:Union[List[Dict[str,str]],str] = ''

        if uLinkType=='widget':
            uWidgetName = ReplaceVars(oAction.dActionPars.get('widgetname',''))
            vCmd =            [
                               {'name':'Check if widget exists on current page (varlink)','string':'getwidgetattribute','widgetname':uWidgetName,'attributename':'exists','retvar':'TMPWIDGETEXISTS'},
                               {'name':'Update If Exists (varlink)'                      ,'string':'updatewidget', 'widgetname':uWidgetName,'condition':'$var(TMPWIDGETEXISTS)==1'}
                              ]
        elif uLinkType=='call':
            uActionName     = ReplaceVars(oAction.dActionPars.get('actionname',''))
            vCmd            = '{"string":"call %s"}' % uActionName
        elif uLinkType=='action':
            vCmd            = ReplaceVars(oAction.dActionPars.get('parameters',''))

        if not vCmd:
            return eReturnCode.Error

        if not uDelete:
            SetVarLink(uVarName=uVarName,oActions=vCmd)
        else:
            DelVarLink(uVarName=uVarName,oActions=vCmd)
        return eReturnCode.Nothing

    def ExecuteActionForIn(self,oAction:cAction) -> eReturnCode:
        """
        WikiDoc:Doc
        WikiDoc:Context:ActionsDetails
        WikiDoc:Page:Actions-ForIn
        WikiDoc:TOCTitle:forin

        = ForIn =
        Loops through an array of custom vars

        <div style="overflow:auto; ">
        {| class="wikitable"
        ! align="left" | Attribute
        ! align="left" | Description
        |-
        |string
        |forin
        |-
        |varname
        |Variable name to loop through (without brackets)
        |-
        |level
        |the bracket level to use (from left), 1 = leftmost
        |-
        |actionname
        |multi line action / macro name to call for each var
        |-
        |breakvar
        |Break Var to exit the loop, set to 1 to exit the forin loop
        |}</div>
        A short example:
        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="loop through vars" string="forin" varname="myarray[]"  level="1" actionname="fkt dosomething"/>
        </syntaxhighlight></div>

        Given, you have the following var array

        myarray[1] = "Apple"
        myarray[2] = "Orange"
        myarray[3] = "Cherry"

        This will create the following pars for the first iteration

        Varname:
        $par(forin_value)    = "Apple"
        $par(forin_var)      = "myarray[1]"
        $par(forin_varcore)  = "myarray"
        $par(forin_index)    = "1"

        <div style="overflow-x: auto;"><syntaxhighlight  lang="xml">
        <action name="loop through vars" string="forin" varname="myarray[1]_subelement[]" dstvarname="elementname" level="2" actionname="fkt dosomething"/>
        </syntaxhighlight></div>

        Given, you have the following var array

        myarray[1]_sublement[1] = "Green Apple"
        myarray[1]_sublement[2] = "Red Apple"
        myarray[1]_sublement[3] = "Yellow Apple"
        myarray[2]_sublement[1] = "Green Orange"
        myarray[2]_sublement[2] = "Orange Orange"
        myarray[3]_sublement[1] = "Small Cherry"

        This will create the following subvars for the second iteration. Note, it will iterate only through the Apples, not through the oranges

        Varname:
        $par(forin_value)    = "Red Apple"
        $par(forin_var)      = "myarray[1]_sublement[2]"
        $par(forin_varcore)  = "myarray[1]_sublement"
        $par(forin_index)    = "2"

        WikiDoc:End
        """

        self.oEventDispatcher.LogAction(uTxt='ForIn',oAction=oAction)
        uVarName:str            = ReplaceVars(oAction.dActionPars.get('varname',''))
        iLevel:int              = ToInt(oAction.dActionPars.get('level','1'))
        uActionName:str         = ReplaceVars(oAction.dActionPars.get('actionname',''))
        uBreakVar:str           = ReplaceVars(oAction.dActionPars.get('breakvar',''))
        aActions:List[cAction]  = []
        aVars:List[str]         = Var_GetArray(uVarName = uVarName,iLevel = iLevel,bSort=True)

        if len(aVars)==0:
            Logger.warning(f"ForIn loop on empty Array! : {uVarName}")

        if uBreakVar:
            SetVar(uVarName = uBreakVar, oVarValue = '0')

        uVar:str
        uVarCore:str
        uVarIndex:str
        iPosStart:int
        iPosEnd:int

        for uVar in aVars:
            uVarCore  = ''
            uVarIndex = ''
            iPosStart = Find_nth_Character(uVar,'[',iLevel)
            iPosEnd   = Find_nth_Character(uVar,']',iLevel)
            if iPosEnd>iPosStart:
                uVarCore  = uVar[:iPosStart]
                uVarIndex = uVar[iPosStart+1:iPosEnd]

            if uBreakVar == '':
                self.oEventDispatcher.AddToSimpleActionList(aActionList=aActions,
                                                            aActions=[{'name':'Call ForIn Action',
                                                                       'string':'call','actionname':uActionName,
                                                                       "forin_value":GetVar(uVarName = uVar),
                                                                       "forin_var":uVar,
                                                                       "forin_varcore":uVarCore,
                                                                       "forin_index":uVarIndex,}])
            else:
                self.oEventDispatcher.AddToSimpleActionList(aActionList=aActions,
                                                            aActions=[{'name':'Call ForIn Action',
                                                                       'string':'call','actionname':uActionName,
                                                                       'forin_value':GetVar(uVarName = uVar),
                                                                       'forin_var':uVar,
                                                                       'forin_varcore':uVarCore,
                                                                       'forin_index':uVarIndex,
                                                                       'condition':'$var('+uBreakVar+')==0'}])

        self.oEventDispatcher.ExecuteActionsNewQueue(aActions=aActions,oParentWidget=None,uQueueName=f'{GetActiveQueue().uName}_ForIn')
        return eReturnCode.Nothing



    #experimental
    def ExecuteActionSetGlobalVar(self,oAction:cAction) -> eReturnCode:

        """
        setglobalvar:
            sets a internal Globar Var with a value
            Parameter:
            varname:  variable to use
            varvalue: value to set
        """

        uVarName:str       = ReplaceVars(oAction.dActionPars.get('varname',''))
        uValue:str         = ReplaceVars(oAction.dActionPars.get('varvalue',''))

        try:
            if Globals.__getattribute__(uVarName) is not None:
                vTmp=Globals.__getattribute__(uVarName)
                if type(vTmp) is str:
                    Globals.__setattr__(uVarName, uValue)
                if type(vTmp) is int:
                    Globals.__setattr__(uVarName, ToInt(uValue))
                if type(vTmp) is float:
                    Globals.__setattr__(uVarName, ToFloat(uValue))
                if type(vTmp) is bool:
                    Globals.__setattr__(uVarName, ToBool(uValue))
        except Exception as e:
            LogError(uMsg=f'Action: SetGlobalVar: Can\'t find global var: {uVarName}')
        return eReturnCode.Nothing