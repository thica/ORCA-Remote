# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import cast
from typing import List
from typing import Tuple
from typing import Dict
from typing import Union
from typing import Optional

from xml.etree.ElementTree           import Element


from kivy.logger            import Logger

from ORCA.utils.LogError    import LogError
from ORCA.ui.ShowErrorPopUp import ShowErrorPopUp

from ORCA.vars.Replace      import ReplaceVars
from ORCA.utils.typeconvert import ToFloat2
from ORCA.action.Action import cAction



# One Character Conditions at the end
aConditions: List[str] = ['==', '!=', '<>', '>=', '<=', '=', '<', '>']

def SplitCondition(*,uCondition: str) -> Tuple[str,str,str]:
    """
    Splits a condition string by operators
    :param string uCondition: Condition to split
    :return: tuple: [0]=uConditionCheckType, [1]=uConditionVar, [2]=uConditionValue
    """
    try:
        for uConditionSeparator in aConditions:
            aRsp:List[str] = uCondition.split(uConditionSeparator)
            if len(aRsp) == 2:
                uConditionCheckType:str = uConditionSeparator
                uConditionVar:str       = aRsp[0].strip()
                uConditionValue:str     = aRsp[1].strip()
                return uConditionCheckType,uConditionVar,uConditionValue
    except Exception as e:
        Logger.error(f'SplitCondition failed: {e}')
    return '', '', ''

def CheckCondition(*,oPar: Union[Dict,cAction,Element], uName:str='') -> bool:
    """
    Checks if a condition is true
    We check for Single Click and Double Click
    ConditionTypes: '==' , '!='  compares Strings
    ConditionTypes: '<' , '>' , '<=' , '>=' compares numbers (as float)
    ConditionVar / ConditionValue: If Starts with '$' , the Application Vars are referenced

    :param cAction|dict oPar: Either an cAction or a dict
    :param str uName: Text to show to identify the condition check
    :return: True, if condition checks to true
    """


    try:

        uConditionVar: Optional[str] = ''
        uConditionValue: Optional[str] = ''
        uConditionCheckType: Optional[str] =''

        oAction: Optional[cAction] = None
        if isinstance(oPar, cAction):
            oAction = oPar
            oPar = oAction.dActionPars
            if uName == '':
                uName = oAction.uActionName

        uConditionCheckType = cast(Dict, oPar).get('conditionchecktype')
        uCondition: str = cast(Dict, oPar).get('condition')
        uContext: str = cast(Dict, oPar).get('varcontext', '')

        if not uConditionCheckType and not uCondition:
            return True

        uConditionVar = cast(Dict, oPar).get('conditionvar') or ''
        uConditionValue = cast(Dict, oPar).get('conditionvalue') or ''

        if uCondition:
            uConditionCheckType, uConditionVar, uConditionValue = SplitCondition(uCondition=uCondition)
            if not uConditionCheckType:
                if uName:
                    Logger.warning(f'{uName}: Invalid condition [{uCondition}], assuming True')
                else:
                    Logger.warning(f'Invalid condition [{uCondition}], assuming True')
                return True

        bRet: bool = False

        if oAction is not None and oAction.oParentWidget is not None:
            if not oAction.uActionTapType == 'both':
                if oAction.uActionTapType == 'single':
                    if oAction.oParentWidget.uTapType == 'double_up':
                        return bRet
                if oAction.uActionTapType == 'double':
                    if not oAction.oParentWidget.uTapType == 'up':
                        return bRet

        uVar: str = ReplaceVars(uConditionVar, uContext)
        # if uVar.startswith('$var('):
        #     uVar = ReplaceVars(uVar, uContext)

        if '$var' in uVar:
            uVar = ReplaceVars(uVar)

        if '$cvar' in uVar:
            uVar = ReplaceVars(uVar,uContext)

        uValue: str              = ReplaceVars(uConditionValue, uContext)
        uConditionCheckType      = ReplaceVars(uConditionCheckType, uContext)

        match uConditionCheckType:
            case '==' | '=':
                if uVar == uValue:
                    bRet = True
            case '!=' | '<>':
                if uVar != uValue:
                    bRet = True
            case _:
                fValue: float
                bIsValue: bool
                fVar: float
                bIsVar: bool
                fValue, bIsValue = ToFloat2(uValue)
                fVar, bIsVar     = ToFloat2(uVar)

                if bIsValue and bIsVar:
                    match uConditionCheckType:
                        case '>':
                            if fVar > fValue:
                                bRet = True
                        case '>=':
                            if fVar >= fValue:
                                bRet = True
                        case '<':
                            if fVar < fValue:
                                bRet = True
                        case '<=':
                            if fVar <= fValue:
                                bRet = True

        if uName:
            Logger.debug(f'{uName}: Checking condition [{uConditionVar}]:[{uVar}][{uConditionCheckType}][{uValue[:100]}] returns {str(bRet)}')
        else:
            Logger.debug(f'Checking condition [{uConditionVar}]:[{uVar}][{uConditionCheckType}][{uValue[:100]}] returns {str(bRet)}')
        return bRet

    except Exception as e:
        ShowErrorPopUp(uMessage=LogError(uMsg=f'CheckCondition: Cannot validate option: {uConditionVar} {uConditionCheckType} {uConditionValue}', oException=e))
        return False

