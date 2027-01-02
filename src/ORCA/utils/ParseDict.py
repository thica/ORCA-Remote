# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Dict
from typing import Union

from ORCA.utils.Wildcard        import MatchWildCard
from ORCA.utils.typeconvert     import ToUnicode
from ORCA.utils.LogError        import LogError

__all__ = ['ParseDictKeyTree',
           'ParseDictAny',
           'ParseDictAll']

def ParseDictAll(*,vObj:Union[List,Dict],uPrefix:str) -> Dict[str,str]:
    """Returns all values from a nested JSON"""
    iLevel:int               = 0
    dResult:Dict[str,str]    = {}
    iOrgLevel:int

    # noinspection PyShadowingNames
    def Extract(vObj:Union[List,Dict], dResult:Dict[str,str],uPrefix:str,iLevel:int):
        """Recursively collects values of keys in JSON tree."""
        iLevel += 1
        uFoundKey:str
        vValue:Union[List,Dict,str]
        uResult:str

        if isinstance(vObj, dict):
            for uFoundKey, vValue in vObj.items():
                if isinstance(vValue, dict):
                    Extract(vValue, dResult, uPrefix+'_'+uFoundKey,iLevel)
                elif isinstance(vValue,list) and len(vValue) > 0 and isinstance(vValue[0], (dict,list)):
                    iIndex:int=0
                    for vValue2 in vValue:
                        # Extract(vValue2, dResult, uPrefix+'_'+uFoundKey,iLevel)
                        Extract(vValue2, dResult, f'{uPrefix}_{uFoundKey}[{iIndex:d}]', iLevel)
                        iIndex+=1
                elif isinstance(vValue,list):
                    iIndex:int=0
                    for uResult in vValue:
                        dResult[f'{uPrefix}_{uFoundKey}[{iIndex:d}]'] = ToUnicode(uResult)
                        iIndex+=1
                else:
                    dResult[f'{uPrefix}_{uFoundKey}']=ToUnicode(vValue)
        elif isinstance(vObj, list):
            iIndex:int=0
            for vItem in vObj:
                iOrgLevel =  iLevel
                Extract(vItem, dResult, f'[{uPrefix}{iIndex:d}]', iLevel - 1)
                iLevel = iOrgLevel
        return dResult
    return Extract(vObj, dResult, uPrefix,iLevel)

def ParseDictKeyTree(*,vObj:Union[List,Dict], aKeys:List) -> List:
    """Pull all values of specified key from nested JSON."""
    iLevel:int      = 0
    aResult:List    = []
    iOrgLevel:int


    # noinspection PyShadowingNames
    def Extract(vObj:Union[List,Dict], aResult:List, aKeys:List,iLevel:int):
        """Recursively search for values of key in JSON tree."""
        try:
            if iLevel>=len(aKeys):
                aResult.append(ToUnicode(vObj))
                return aResult

            uSearchKey:str = aKeys[iLevel]
            iLevel += 1
            uFoundKey:str
            vValue:Union[List,Dict,str]
            uResult:str

            if isinstance(vObj, dict):
                for uFoundKey, vValue in vObj.items():
                    if MatchWildCard(uValue=uFoundKey,uMatchWithWildCard=uSearchKey):
                        if isinstance(vValue, dict):
                            Extract(vValue, aResult, aKeys,iLevel)
                        elif isinstance(vValue,list) and len(vValue) > 0 and isinstance(vValue[0], (dict,list)):
                            Extract(vValue, aResult, aKeys,iLevel)
                        elif isinstance(vValue,list):
                            for uResult in vValue:
                                aResult.append(uResult)
                        else:
                            aResult.append(vValue)
            elif isinstance(vObj, list):
                for vItem in vObj:
                    iOrgLevel =  iLevel
                    Extract(vItem, aResult, aKeys, iLevel-1)
                    iLevel = iOrgLevel
            return aResult
        except Exception as e:
            LogError(uMsg='Parser Error: Extract',oException=e)
            return []
    return Extract(vObj, aResult, aKeys,iLevel)

def ParseDictAny(*,vObj:Union[List,Dict], uSearchKey:str, bSingleValue:bool=False) -> Union[List,str]:
    """Pull all values of specified key from nested JSON."""
    aResult:List    = []

    # noinspection PyShadowingNames
    def Extract(vObj:Union[List,Dict], aResult:List, uSearchKey):
        """Recursively search for values of key in JSON tree."""
        uFoundKey:str
        vValue:Union[List,Dict,str]
        uResult:str

        if isinstance(vObj, dict):
            for uFoundKey, vValue in vObj.items():
                if isinstance(vValue, dict):
                    Extract(vValue, aResult, uSearchKey)
                elif isinstance(vValue,list) and len(vValue) > 0 and isinstance(vValue[0], (dict,list)):
                    Extract(vValue, aResult, uSearchKey)
                elif isinstance(vValue,list):
                    if MatchWildCard(uValue=uFoundKey,uMatchWithWildCard=uSearchKey):
                        for uResult in vValue:
                            aResult.append(uResult)
                else:
                    if MatchWildCard(uValue=uFoundKey,uMatchWithWildCard=uSearchKey):
                        aResult.append(vValue)
        elif isinstance(vObj, list):
            for vItem in vObj:
                Extract(vItem, aResult, uSearchKey)
        return aResult

    Extract(vObj, aResult, uSearchKey)
    if bSingleValue:
        if len(aResult)>0:
            return aResult[0]
        else:
            return ""
    else:
        return aResult

