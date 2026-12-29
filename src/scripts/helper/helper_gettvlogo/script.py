# -*- coding: utf-8 -*-
#

"""
    ORCA Open Remote Control Application
    Copyright (C) 2013-2027  Carsten Thielepape
    Please contact me by : https://www.orca-remote.org

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

from typing                                 import Dict
from typing                                 import List
from typing                                 import Union
from typing                                 import Optional
from itertools                              import product

import json
from os.path                                import getmtime
from kivy                                   import Logger

from ORCA.scripts.BaseScript                import cBaseScript
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.utils.FileName                    import cFileName
from ORCA.utils.Path                        import cPath
from ORCA.utils.typeconvert                 import ToBool
from ORCA.Globals                           import Globals


'''
<root>
  <repositorymanager>
    <entry>
      <name>TV Logos Helper Script</name>
      <description language='English'>Helper Scripts to find TV Logos</description>
      <description language='German'>Hilfs Skript um TV-Logos zu finden</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/helper/helper_gettvlogo</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/helper_gettvlogo.zip</sourcefile>
          <targetpath>scripts/helper</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

typeReference       = Dict[str,str]
typeReferences      = Dict[str,typeReference]


class cLogoItem:
    """
    Helper class to represent a logo item
    """
    def __init__(self,*,uLogoKey:str,uFnLogo:str):
        self.uLogoKey:str      = uLogoKey
        self.uFnLogo:str       = uFnLogo

class cLogosForFolder(Dict[str,cLogoItem]):
    """
    Helper class to represent a dictionary of logo items
    """
    pass

class cScript(cBaseScript):
    """
    WikiDoc:Doc
    WikiDoc:Context:Scripts
    WikiDoc:Page:Scripts-helper_tvlogos
    WikiDoc:TOCTitle:Helper Script TV-Logos
    = TV-Logos Helper =

    This is a helper script for Enigma commands
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |cmd_type
    |The requested helper function: can be "get_tvlogofile","normalize_reference" or "normalize_channelname"
    |-
    |reference
    |for "normalize_reference": The reference string to be normalized, for "get_tvlogofile" the reference to find
    |-
    |channelname
    |for "normalize_channelname": The channelname string to be normalized, for "get_tvlogofile" the name to find
    |-
    |removehd
    |for "normalize_channelname": boolean flag if HD, UHD / SD flags should be removed
    |-
    |logopackfoldername
    |For "get_tvlogofile": the name of the folder (only the folder name, not the fullpath) in "recources" , below "tvlogos"
    |}</div>

    Remarks:
    "get_tvlogofile": Return a logo filename for the given reference or channelname
    "get_channelreference": Will return the channel reference for a channel number
    "assign_channels": Sets the TV Logos for the parsed channels

    WikiDoc:End
    """

    def __init__(self):
        super().__init__()
        self.uType:str                  = 'HELPERS'
        self.uIniFileLocation:str       = 'none'
        self.dLogoPackFolder:Dict[str,cLogosForFolder] =  {}
        self.dReferences:typeReferences = {}
        self.dReferencesEx: Dict = {}
        # modification time of the loaded srp.orca per logo pack
        self.dReferencesModified: Dict[str,float] = {}

    def Init(self, uObjectName: str, oFnObject: Union[cFileName, None] = None) -> None:
        """ Main Init, loads the Enigma Script"""
        super().Init(uObjectName= uObjectName, oFnObject=oFnObject)

    def RunScript(self, *args, **kwargs) -> Union[Dict,None]:
        """ Main Entry point, parses the cmd_type and calls the relevant functions """
        super().RunScript(*args, **kwargs)
        uCmdType:str
        try:
            if 'cmd_type' in kwargs:
                uCmdType = kwargs['cmd_type']
                if uCmdType == 'get_tvlogofile':
                    return self.GetTVLogoFile(**kwargs)
                elif uCmdType == 'normalize_reference':
                    return self.NormalizeReference(**kwargs)
                elif uCmdType == 'normalize_channelname':
                    return self.NormalizeChannelName(**kwargs)
            return None
        except Exception as e:
            self.ShowError(uMsg='Can\'t run Get TV-Logos Helper script, invalid parameter',uParConfigName=self.uConfigName,oException=e)
            return {"ret":1}

    def GetTVLogoFile(self, **kwargs) -> Dict:
        """
        Sets the TV Logos for the parsed channels

        :param kwargs: argument dic, need to have definitionalias, interface, configname, force
        """
        try:
            uLogoPackFolderName:str         = ReplaceVars(kwargs['logopackfoldername'])
            uReference:str                  = ReplaceVars(kwargs['reference'])
            uChannelName:str                = ReplaceVars(kwargs['channelname'])
            uFnChannel:str
            uFnChannel=self.FindChannelLogo(uLogoPackFolderName=uLogoPackFolderName,uChannelName=uChannelName,uReference=uReference)
            return {'ret':0,'filename':uFnChannel}
        except Exception as e:
            self.ShowError(uMsg='Can\'t find TV Logos', uParConfigName='',oException=e)
            return {'ret':1,'filename':''}

    def FindChannelLogo(self,*,uChannelName:str, uReference:str, uLogoPackFolderName:str) -> str:
        """
        Finds a channel Logo in the list of all Picon files

        :param str uChannelName: The name of the channel to look for
        :param str uReference: The SAT Reference
        :param str uLogoPackFolderName: the name of the folder (only the folder name, not the fullpath) in "recources" , below "tvlogos"
        :return: The picon file name (full path), or "text:Channelname" if picon file can't be found
        """


        try:
            iPos = uChannelName.find('/')
            if iPos>0:
                uChannelName=uChannelName[:iPos]
            uFnLogo = self.FindChannelLogo_sub(uChannelName=uChannelName,uReference=uReference,uLogoPackFolderName=uLogoPackFolderName)
            if uFnLogo == '' or uFnLogo is None:
                uFnLogo = 'text:'+uChannelName
                Logger.warning(f'Can\'t find logo {uChannelName} {uReference} in {uLogoPackFolderName}:')
            return uFnLogo
        except Exception as e:
            Logger.error (f'Error occured finding logo (FindChannelLogo) {uChannelName} {uReference} in {uLogoPackFolderName}: {e}')
            return ''


    def FindChannelLogo_sub(self,*,uChannelName:str, uReference:str, uLogoPackFolderName:str) -> str:
        """
        Helper function to just find a channel picon file, or none if not found

        :param str uChannelName: The name of the channel to look for
        :param str uReference: The SAT Reference
        :param str uLogoPackFolderName: the name of the folder (only the folder name, not the fullpath) in "recources" , below "tvlogos"
        :return: The logo file name (full path), or "" if picon file can't be found
        """

        try:
            uFnLogo:str
            # the references are needed for both searches (by reference and by name)
            self.LoadReferences(oPath=Globals.oPathTVLogos+uLogoPackFolderName,uLogoPackFolderName=uLogoPackFolderName)
            if uReference:
                uFnLogo = self.FindLogoByReference(uLogoPackFolderName=uLogoPackFolderName,uReference=uReference)
                if uFnLogo:
                    return uFnLogo
            return self.FindLogoByChannelName(uLogoPackFolderName=uLogoPackFolderName,uChannelName=uChannelName)
        except Exception as e:
            Logger.error (f'Error occured finding logo (FindChannelLogo_sub) {uChannelName} {uReference} in {uLogoPackFolderName}: {e}')
            return ''


    def FindLogoByReference(self,*,uLogoPackFolderName:str, uReference:str) -> str:
        """
        Finds a channel logo by a give channel reference
        :param uLogoPackFolderName: The name of the folder
        :param uReference: The reference string
        :return: A filename for the channel reference
        """
        try:
            dLogo:Optional[Dict]
            dReferencesEx: Dict[str, Union[Dict,str]] = self.dReferencesEx.get(uLogoPackFolderName,{})
            dLogo = dReferencesEx.get(NormalizeReference(uReference=uReference))
            if dLogo is not None:
                return dLogo['filename']
        except Exception as e:
            Logger.error (f'Error occured finding logo by Reference (FindLogoByReference) {uReference} in {uLogoPackFolderName}: {e}')
        return ""

    def FindLogoByChannelName(self,*,uLogoPackFolderName:str, uChannelName:str) -> str:
        """
        Finds a logo by channel name
        :param uLogoPackFolderName: the logo pack name to use
        :param uChannelName: The name of the channel to check for
        :return: the picon file name of the channel logo
        """

        #todo: https://pypi.org/project/Unidecode/
        # Applyunidecode

        oLogoItem:Optional[cLogoItem]
        uNorm:str
        aSeen:List=[]
        uReference:str
        uFile:str=''

        try:

            self.LoadReferences(oPath=Globals.oPathTVLogos+uLogoPackFolderName,uLogoPackFolderName=uLogoPackFolderName)
            dReferences:Dict=self.dReferencesEx[uLogoPackFolderName]

            uName=uChannelName
            for bSimpleUmlaut, bRemoveNumbers, bAddHD,  bStripPre, bRemoveHD, bRemoveTrailer in product((False, True), repeat=6):
                uNorm = NormalizeName(uName=uName, bRemoveHD=bRemoveHD, bStripPre=bStripPre, bAddHD=bAddHD, bRemoveNumbers=bRemoveNumbers, bRemoveTrailer=bRemoveTrailer, bSimpleUmlaut=bSimpleUmlaut)
                if uNorm in aSeen:
                    continue
                aSeen.append(uNorm)
                # oLogoItem = oLogosForFolder.get(uNorm)
                uReference=dReferences.get(uNorm,'')
                if uReference:
                    uFile=dReferences[uReference]['filename']
                    break
            if uFile:
                return uFile
            else:
                self.ShowDebug(uMsg= f'Channellogo not found: "{uChannelName}"')
        except Exception as e:
            Logger.error (f'Error occured finding logo by Name (FindLogoByChannelName) {uChannelName} in {uLogoPackFolderName}: {e}')
        return ""

    def NormalizeChannelName(self, **kwargs) -> Dict:
        """
        Sets the TV Logos for the parsed channels

        :param kwargs: argument dic, need to have definitionalias, interface, configname, force
        """
        try:
            uChannelName:str                  = ReplaceVars(kwargs['channelname'])
            bRemoveHD:bool                    = ToBool(ReplaceVars(kwargs['removehd']))
            return {"ret":1,"channelname":NormalizeName(uName=uChannelName,bRemoveHD=bRemoveHD)}
        except Exception as e:
            self.ShowError(uMsg='Can\'t run NormalizeChannelName, invalid parameter',uParConfigName=self.uConfigName,oException=e)
            return {"ret":1}

    def NormalizeReference(self, **kwargs) -> Dict:
        """
        Sets the TV Logos for the parsed channels

        :param kwargs: argument dic, need to have definitionalias, interface, configname, force
        """
        try:
            uReference:str                  = ReplaceVars(kwargs['reference'])
            return {"ret":1,"reference":NormalizeReference(uReference=uReference)}
        except Exception as e:
            self.ShowError(uMsg='Can\'t run NormalizeReference, invalid parameter',uParConfigName=self.uConfigName,oException=e)
            return {"ret":1}

    def LoadReferences(self,*,oPath:cPath,uLogoPackFolderName:str) -> None:
        """
        Loads References from a file. A reference file matches a picon file name to a SAT/DVB:C service id, the file name is fixed "srp.index.txt"
        :param oPath: the path to the icon root folder
        :param uLogoPackFolderName: the logo pack folder name
        :return:
        """
        aLines:List[str]
        dLines:Dict
        uLine:str
        uReference:str
        uFileName:str

        oFnReferences = cFileName(oPath) + 'srp.orca'
        fModified:float = 0.0
        if oFnReferences.Exists():
            fModified = getmtime(str(oFnReferences))

        # reload, if the logo pack has been refreshed (tool_createtvlogos) since the last load
        if uLogoPackFolderName in self.dReferencesEx and self.dReferencesModified.get(uLogoPackFolderName) == fModified:
            return

        self.dReferencesEx[uLogoPackFolderName]={}
        self.dReferencesModified[uLogoPackFolderName] = fModified

        if oFnReferences.Exists():
            with open(str(oFnReferences), "r", encoding="utf-8") as oFile:
                self.dReferencesEx[uLogoPackFolderName]=json.load(oFile)


def NormalizeReference(*,uReference:str) -> str:
    """
    Helper function to increase the match rate of icon names to channel names by removing blanks and special characters

    :param str uReference: the core reference
    :return: normalized reference
    """

    aParts=uReference.replace('_',':').split(':')
    if len(aParts)>=6:
        uReference = f'{aParts[3]}:{aParts[4]}:{aParts[5]}'
    return uReference

def NormalizeName(*,uName:str, bRemoveHD:bool = False,bStripPre:bool=False,bAddHD:bool=False,bRemoveNumbers:bool=False, bRemoveTrailer:bool=False, bSimpleUmlaut:bool=False) -> str:
    """
    Helper function to increase the match rate of icon names to channel names by removing blanks and special characters

    :param str uName: the name to normalize
    :param bool bRemoveHD: Remove the 'HD', 'UHD' tags as well
    :param bool bStripPre: Strips everything beore the LAST :
    :param bool bAddHD: Add the " HD" term to the name
    :param bool bRemoveNumbers: Removes all numbers
    :param bool bSimpleUmlaut: Replaces umlauts by the plain letter (ü->u), otherwise by the letter+e convention (ü->ue). The picons use both
    :return: normalized file name
    """

    # the HD tag is removed as last word, before the blanks are removed: otherwise 'zdfhd' would end with 'fhd'
    if bRemoveHD:
        aWords:List[str] = uName.split()
        if len(aWords) > 1 and aWords[-1].lower() in ('uhd','fhd','sd','hd'):
            uName = ' '.join(aWords[:-1])

    if bRemoveTrailer:
        if ' ' in uName:
            uName = uName.rsplit(' ',1)[0]

    removals = str.maketrans("", "", "/\\-_ .")  # Löscht diese Zeichen
    replacements = str.maketrans({"+": "plus"})  # Ersetzt + durch plus
    uName = uName.lower().translate(removals).translate(replacements)

    if bAddHD:
        uName = uName + "hd"

    # special handling for naming convention, if channelname starts with e.g. '|US| CNN'
    if uName.startswith('|') and uName.count('|')==2:
        uName=uName[uName.find('|',2)+1:].strip()

    if bStripPre:
        iPos:int=uName.find(':')
        if iPos!=-1:
            uName=uName[iPos+1:]

    if bRemoveNumbers:
        uName = uName.translate(uName.maketrans('', '', '1234567890'))

    return remove_umlaut(string=uName, bSimple=bSimpleUmlaut)


def remove_umlaut(*,string:str, bSimple:bool=False) -> str:
    """
    Removes umlauts from strings and replaces them with the letter+e convention, or with the plain letter
    :param string: string to remove umlauts from
    :param bSimple: replace by the plain letter (ü->u) instead of the letter+e convention (ü->ue)
    :return: unumlauted string
    """
    if bSimple:
        oUmlaute = str.maketrans({'ä': 'a', 'ö': 'o', 'ü': 'u', 'Ä': 'a', 'Ö': 'o', 'Ü': 'u', 'ß': 'ss'})
    else:
        oUmlaute = str.maketrans({'ä': 'ae', 'ö': 'oe', 'ü': 'ue', 'Ä': 'ae', 'Ö': 'oe', 'Ü': 'ue', 'ß': 'ss'})
    return string.translate(oUmlaute)


'''
<e2movie>
    <e2servicereference>
    1:0:0:0:0:0:0:0:0:0:/media/hdd/movie/20191101 1711 - Sky Cinema Spooky Halloween HD - Die Legende der Wächter.ts
    </e2servicereference>
    <e2title>Die Legende der Wächter</e2title>
    <e2description>Fantasyfilm</e2description>
    <e2descriptionextended>
    Atemberaubend animiertes Fantasyabenteuer für die ganze Familie nach den Kinderbüchern von Kathryn Lasky. - Als die jungen Schleiereulen Sören und Kludd von ihrem Heimatbaum stürzen, werden die Brüder von mysteriösen Eulen gerettet. Doch die Retter entpuppen sich als die diabolischen "Reinsten", die mit Hilfe eines Sklavenheeres ein despotisches Regime errichten wollen. Sören gelingt mit der kleinen Gylfie die Flucht. Gemeinsam suchen sie die legendären Wächter von Ga'Hoole, die schon einmal die "Reinsten" vertrieben haben sollen. 89 Min. AUS/USA 2010. Von Zack Snyder. Ab 6 Jahren
    </e2descriptionextended>
    <e2servicename>Sky Cinema Spooky Halloween HD</e2servicename>
    <e2time>1572624682</e2time>
    <e2length>21:09</e2length>
    <e2tags/>
    <e2filename>
    /media/hdd/movie/20191101 1711 - Sky Cinema Spooky Halloween HD - Die Legende der Wächter.ts
    </e2filename>
    <e2filesize>1397197200</e2filesize>
</e2movie>
'''


