# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Tuple
from typing import List
from typing import Dict
from typing import Any

import  ast
import  tokenize
import  token
from    io import StringIO
import  json

from    kivy.logger             import Logger
from    ORCA.utils.LogError     import LogError
from    ORCA.utils.typeconvert  import ToList
from    ORCA.utils.typeconvert  import ToUnicode
from    ORCA.utils.typeconvert  import ToDic
from    ORCA.utils.typeconvert  import XMLToDic
from    ORCA.utils.ParseDict    import ParseDictKeyTree
from    ORCA.utils.ParseDict    import ParseDictAny
from    ORCA.utils.ParseDict    import ParseDictAll
from    ORCA.vars.Replace       import ReplaceVars
from    ORCA.vars.Access        import SetVar
from    ORCA.vars.Access        import DelVar
import  ORCA.vars.Globals

class cResultParser:
    """ Object to parse results
    ParseFlags:

    L = we parse a list of getvars
    U = Undefined we Parse the first Value
    A = We store all found values as an array
    E = We parse and extend the complete dict/xml

    """
    def __init__(self):
        self.uDebugContext:str              = ''
        self.uContext:str                   = ''
        self.uGlobalDestVar:str             = ''
        self.uLocalDestVar:str              = ''
        self.uGlobalParseResultOption:str   = ''
        self.uGlobalTokenizeString:str      = ''

    def Parse(self,*,uResponse:str,uGetVar:str,uParseResultOption:str,uGlobalDestVar:str,uLocalDestVar:str='',uTokenizeString:str='',uParseResultFlags:str='')->Tuple[str,str]:
        """ The Main Parse Function """
        self.uGlobalDestVar         = uGlobalDestVar
        self.uLocalDestVar          = uLocalDestVar

        if 'L' in uParseResultFlags:
            aTmpGetVar:List        = ToList(uGetVar)
            aTmpLocalDestVar:List  = ToList(uLocalDestVar)
            aTmpGlobalDestVar:List = ToList(uGlobalDestVar)
            uRet1:str=''
            uRet2:str=''
            for iIndex, uGetVar in enumerate(aTmpGetVar):
                # a value without a destination var is not stored
                self.uLocalDestVar  = ''
                self.uGlobalDestVar = ''
                if iIndex < len(aTmpLocalDestVar):
                    self.uLocalDestVar = aTmpLocalDestVar[iIndex]
                if iIndex < len(aTmpGlobalDestVar):
                    self.uGlobalDestVar = aTmpGlobalDestVar[iIndex]
                uRet1,uRet2 = self.ParseSingle(uResponse=uResponse,uGetVar=uGetVar,uParseResultOption=uParseResultOption,uTokenizeString=uTokenizeString,uParseResultFlags=uParseResultFlags)
            self.uLocalDestVar  = uLocalDestVar
            self.uGlobalDestVar = uGlobalDestVar
            return uRet1,uRet2
        return self.ParseSingle(uResponse=uResponse,uGetVar=uGetVar,uParseResultOption=uParseResultOption,uTokenizeString=uTokenizeString,uParseResultFlags=uParseResultFlags)

    def _SetVar(self,uValue:str,uDebugMessage:str,uAddName:str='')->None:
        """ Sets the vars, which contains the parse results """
        if self.uLocalDestVar != '':
            self.ShowDebug(f'Local:  {uDebugMessage} : [{self.uLocalDestVar + uAddName}]=[{uValue}]')
            SetVar(uVarName = self.uLocalDestVar+uAddName, oVarValue = uValue, uContext = self.uContext)
        if self.uGlobalDestVar != '':
            if self.uGlobalDestVar.startswith('$var('):
                self.uGlobalDestVar=ReplaceVars(self.uGlobalDestVar)
            self.ShowDebug(f'Global: {uDebugMessage} : [{self.uGlobalDestVar + uAddName}]=[{uValue}]')
            SetVar(uVarName = self.uGlobalDestVar+uAddName, oVarValue = uValue)
            SetVar(uVarName = 'RESULT', oVarValue = uValue)
            SetVar(uVarName = 'GLOBALDESTVAR', oVarValue = self.uGlobalDestVar+uAddName)

    def _SetVarArray(self,aValues:List,uDebugMessage:str)->None:
        """ Sets the vars as an array (var[0], var[1], ...), elements of a previous result are deleted """
        uLocalDestVar:str  = self.uLocalDestVar
        uGlobalDestVar:str = ReplaceVars(self.uGlobalDestVar)

        self._DelArrayElements(uVarName=uLocalDestVar, uContext=self.uContext)
        self._DelArrayElements(uVarName=uGlobalDestVar)

        for iIndex, vValue in enumerate(aValues):
            if uLocalDestVar:
                self.uLocalDestVar = f'{uLocalDestVar}[{iIndex}]'
            if uGlobalDestVar:
                self.uGlobalDestVar = f'{uGlobalDestVar}[{iIndex}]'
            self._SetVar(ToUnicode(vValue),uDebugMessage)
        self.uLocalDestVar  = uLocalDestVar
        self.uGlobalDestVar = uGlobalDestVar

    # noinspection PyMethodMayBeStatic
    def _DelArrayElements(self,*,uVarName:str,uContext:str='')->None:
        """ Deletes the direct elements of an array (var[0]), but not the sub elements (var[0]_name) """
        if uVarName == '':
            return
        uVarName = ReplaceVars(uVarName)
        uPrefix:str = f'{uContext}{uVarName}['
        for uName in list(ORCA.vars.Globals.dUserVars):
            if uName.startswith(uPrefix) and uName.find(']',len(uPrefix)) == len(uName)-1:
                DelVar(uVarName=uName)

    def SetVar2(self, uValue:str, uLocalDestVar:str, uGlobalDestVar:str, uDebugMessage:str, uAddName:str='')->None:
        """ As _SetVar, but with given var names """
        self.uGlobalDestVar         = uGlobalDestVar
        self.uLocalDestVar          = uLocalDestVar
        return self._SetVar(uValue=uValue,uDebugMessage=uDebugMessage,uAddName=uAddName)

    def ParseSingle(self,*,uResponse:str,uGetVar:str,uParseResultOption:str, uTokenizeString:str='', uParseResultFlags='')->Tuple[str,str]:
        """ Parses a single result """

        tRetDefault:Tuple[str,str] = '',''

        if uParseResultOption == '':
            uParseResultOption = self.uGlobalParseResultOption

        self.ShowDebug('Response: '+ToUnicode(uResponse))

        if uParseResultOption == 'no' or uParseResultOption == '':
            return tRetDefault

        if uParseResultOption != 'store' and uParseResultOption != 'storebinary' and uParseResultOption != 'tokenize' and uGetVar=='' and not 'E' in uParseResultFlags and uParseResultOption!="list":
            return tRetDefault

        try:
            match uParseResultOption:
                case 'store':       return self._Parse_Store(uResponse)
                case 'storebinary': return self._Parse_StoreBinary(uResponse)
                case 'tokenize':    return self._Parse_Tokenize(uResponse,uGetVar,uTokenizeString)
                case 'xml':         return self._Parse_XML(uResponse,uGetVar,uParseResultFlags)
                case 'dict':        return self._Parse_Dict(uResponse,uGetVar,uParseResultFlags)
                case 'list':        return self._Parse_List(uResponse)
                case 'json':
                    if uGetVar or "E" in uParseResultFlags:
                        return self._Parse_Json(uResponse,uGetVar,uParseResultFlags)
                case _:              pass
        except Exception as e:
            self.ShowError('Can\'t parse result',oException=e)
            return tRetDefault
        return tRetDefault

    def _Parse_Store(self,uResponse:str) ->Tuple[str,str]:
        """ Just stores the result """
        uResponse = ToUnicode(uResponse)
        self._SetVar(uResponse,'Storing Responses')
        return '',uResponse

    def _Parse_StoreBinary(self,vResponse:Any) ->Tuple[str,Any]:
        """ Just stores the result """
        self._SetVar(vResponse,'Storing Responses')
        return '',vResponse


    def _Parse_Tokenize(self,uResponse:str,uGetVar:str,uParseResultTokenizeString:str)->Tuple[str,str]:
        """ tokenizes the result """
        uCmd:str = ''
        uResponse = ToUnicode(uResponse)
        if uResponse == '':
            self._SetVar(uResponse,'_Parse_Tokenize: Storing Empty Response')
            return uGetVar,uResponse

        if uParseResultTokenizeString == '':
            uParseResultTokenizeString = self.uGlobalTokenizeString
        if uParseResultTokenizeString == '':
            uParseResultTokenizeString = ':'

        for uLine in uResponse.splitlines():
            aResp:List[str] = uLine.split(uParseResultTokenizeString)
            if len(aResp) > 1:
                uCmd      = aResp[0]
                uResponse = aResp[1]
            if len(aResp) == 2:
                self._SetVar(uResponse,'Tokenized one result',uCmd)
            elif len(aResp) > 2:
                for iIndex in range(1,len(aResp)):
                    self._SetVar(aResp[iIndex],'Tokenized multi results',f'{uCmd}_{iIndex}')
            else:
                self._SetVar(uResponse,'No Tokens found, storing result')
        return uCmd,uResponse

    def _Parse_Json(self,uResponse:str,uGetVar:str,uParseResultFlags:str)->Tuple[str,str]:
        """ parses the result a json """
        uResponse:str = ToUnicode(uResponse)
        vJsonResponse:Any

        if uResponse.strip() == '':
            self.ShowDebug('Empty response, nothing to parse')
            return '',''

        try:
            vJsonResponse = json.loads(uResponse)
        except Exception:
            try:
                vJsonResponse = json.loads(fixLazyJsonWithComments(uResponse))
            except Exception:
                try:
                    # python syntax, eg u'text'
                    vJsonResponse = ast.literal_eval(uResponse.strip())
                except Exception:
                    self.ShowError(f'Response is not a valid json string, vars are not changed: {uResponse[:200]}')
                    return '',''
        return self._Parse_Dict(uResponse=vJsonResponse,uGetVar=uGetVar,uParseResultFlags=uParseResultFlags)

    def _Parse_Dict(self,uResponse:Any,uGetVar:str,uParseResultFlags:str)->Tuple[str,str]:
        """ parses the result as dict """
        uResult:str = ''
        aResult:List
        #some hacks, if got the wrng response types
        if not isinstance(uResponse,dict):
            if isinstance(uResponse,str):
                uText:str = uResponse.strip()
                if uText == '':
                    self.ShowDebug('Empty response, nothing to parse')
                    return '',''
                if uText[0] == '[':
                    uResponse = ToList(uText)
                elif uText[0] == '{':
                    uResponse = ToDic(uText)
                    if not uResponse and uText[1:-1].strip() != '':
                        # invalid response: ToDic has logged the error, the vars are not changed
                        return '',''
                else:
                    Logger.warning(f"cResultParser _Parse_Dict a string instead of a dict given {uResponse}")
                    return uGetVar,uResponse
            if isinstance(uResponse,(int,float)):
                Logger.warning(f"cResultParser _Parse_Dict an int instead of a dict given {uResponse}")
                return uGetVar, str(uResponse)

            # Flag E uses the first element of a list only
            if not isinstance(uResponse,list) or 'E' in uParseResultFlags:
                uResponse = ToDic(uResponse)
        if isinstance(uResponse,(dict,list)):
            if 'U' in uParseResultFlags:
                aResult = ParseDictAny(vObj=uResponse,uSearchKey=uGetVar)
            else:
                if 'E' in uParseResultFlags:
                    dResult=ParseDictAll(vObj=uResponse,uPrefix='')
                    uLocalDestVar  = self.uLocalDestVar
                    uGlobalDestVar = self.uGlobalDestVar
                    for uFoundKey, uValue in dResult.items():
                        if uLocalDestVar:
                            self.uLocalDestVar = uLocalDestVar + '%s' % uFoundKey
                        if uGlobalDestVar:
                            self.uGlobalDestVar = uGlobalDestVar + '%s' % uFoundKey
                        self._SetVar(uValue, 'Dictionary value')
                    self.uLocalDestVar  = uLocalDestVar
                    self.uGlobalDestVar = uGlobalDestVar
                    return uGetVar,uResult
                else:
                    # ToList converts numbers, but the keys are always text
                    aResult = ParseDictKeyTree(vObj=uResponse, aKeys=[ToUnicode(vKey) for vKey in ToList(uGetVar)])

            if aResult:
                if not "A" in uParseResultFlags:
                    uResult = ToUnicode(aResult[0])
                    self._SetVar(uResult,'Dictionary value')
                else:
                    self._SetVarArray(aResult,'Dictionary value')
                    uResult = ToUnicode(aResult[-1])
            else:
                if "A" in uParseResultFlags:
                    self._SetVarArray([],'Dictionary value')
                self._SetVar(uResult, 'Dictionary value')
            return uGetVar,uResult
        else:
            self.ShowDebug('Warning: can\'t parse none dict as dict:' + ToUnicode(uResponse))
        return '',''

    def _Parse_XML(self,uResponse:str,uGetVar:str,uParseResultFlags:str)->Tuple[str,str]:
        """ parses the result as xml """

        if uResponse == '':
            return '', ''

        dResponse = XMLToDic(uResponse)
        if not dResponse:
            # invalid xml: XMLToDic has logged the error, the vars are not changed
            return '',''
        return self._Parse_Dict(uResponse=dResponse,uGetVar=uGetVar,uParseResultFlags=uParseResultFlags)


    def _Parse_List(self,uResponse:Any)->Tuple[str,str]:
        """ parses the result as list """
        uResult:str = ToUnicode(uResponse)
        if uResult.strip() == '':
            self.ShowDebug('Empty response, nothing to parse')
            return '', uResult
        self._SetVarArray(ToList(uResponse),'List value')
        return '', uResult

    def ShowDebug(self,uMsg:str) ->str:
        """ Creates a parser debug message """
        if self.uDebugContext != '':
            uRet=self.uDebugContext + ': ' + uMsg
        else:
            uRet = uMsg

        Logger.debug (uRet)
        return uRet

    def ShowInfo(self,uMsg:str) ->str:
        """ Creates a parser info message """
        if self.uDebugContext != '':
            uRet=self.uDebugContext + ': ' + uMsg
        else:
            uRet = uMsg
        Logger.info (uRet)
        return uRet

    def ShowError(self,uMsg:str, oException:Any=None)-> str:
        """ Creates a parser error message """
        iErrNo:int = 0

        if oException is not None:
            if hasattr(oException,'errno'):
                iErrNo = oException.errno
        if iErrNo is None:
            iErrNo = 12345
        uRet = LogError (uMsg=self.uDebugContext +': ' + uMsg + ' (%d) ' % iErrNo, oException=oException)
        return uRet

def fixLazyJsonWithComments (in_text):
    """ Same as fixLazyJson but removing comments as well """

    result = []
    tokengen = tokenize.generate_tokens(StringIO(in_text).readline)

    sline_comment = False
    mline_comment = False
    last_token    = ''

    for tokid, tokval, _, _, _ in tokengen:
        # ignore single line and multi line comments
        if sline_comment:
            if (tokid == token.NEWLINE) or (tokid == tokenize.NL):
                sline_comment = False
            continue

        # ignore multi line comments
        if mline_comment:
            if last_token.endswith('*') and tokval == '/':
                mline_comment = False
                last_token    = ''
            else:
                last_token    = tokval
            continue

        # fix unquoted strings
        if tokid == token.NAME:
            if tokval not in ['true', 'false', 'null', '-Infinity', 'Infinity', 'NaN']:
                tokid = token.STRING
                tokval = '"%s"' % tokval

        # fix single-quoted strings
        elif tokid == token.STRING:
            if tokval.startswith ("'"):
                tokval = '"%s"' % tokval[1:-1].replace ('"', '\\"')

        # remove invalid commas
        elif tokid == token.OP and (tokval == '}' or tokval == ']'):
            if len(result) > 0 and result[-1][1] == ',':
                result.pop()

        # detect single-line comments
        elif tokval == '//':
            sline_comment = True
            continue

        # detect multiline comments
        elif last_token == '/' and tokval.startswith('*'):
            result.pop() # remove previous token
            mline_comment = True
            last_token    = ''
            continue

        result.append((tokid, tokval))
        last_token = tokval

    return tokenize.untokenize(result)
