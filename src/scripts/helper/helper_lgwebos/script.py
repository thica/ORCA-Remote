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
from __future__                             import annotations
from typing                                 import TYPE_CHECKING
from typing                                 import Dict
from typing                                 import List
from typing                                 import Union
from typing                                 import Optional
import sys
from collections                            import OrderedDict
from ORCA.scripts.BaseScript                import cBaseScript
from ORCA.vars.Access                       import GetVar
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.utils.typeconvert                 import EscapeUnicode
from ORCA.utils.typeconvert                 import ToList
from ORCA.utils.FileName                    import cFileName
from ORCA.utils.Path                        import cPath
from ORCA.Globals                           import Globals
sys.path.append(str(cPath(Globals.oPathScripts + "/common_modules")))

if TYPE_CHECKING:
    from ORCA.interfaces.BaseInterface import cBaseInterFace
    from ORCA.interfaces.BaseInterfaceSettings import cBaseInterFaceSettings
    from scripts.common_modules.tv_channels import GetChannelReferenceSub
    from scripts.common_modules.tv_channels import AssignChannelsSub
else:
    from tv_channels import GetChannelReferenceSub
    from tv_channels import AssignChannelsSub

typeReference       = Dict[str,str]
typeReferences      = Dict[str,typeReference]

typeSingleChannel   = Dict[str,Union[int,str]]
typeChannels        = Dict[int,typeSingleChannel]
typeMoviedetails    = Dict[str,str]
typeMovies          = Dict[str,typeMoviedetails]
typeMovieList       = Dict[str,typeMovies]

typeBouquetChannels = Dict[int,typeSingleChannel]
typeBouquetDetails  = Dict[str,Union[typeBouquetChannels,int,str]]
typeBouquetsList    = List[typeBouquetDetails]


typeServiceList    = Dict[str,Union[typeReferences,typeBouquetsList,Dict]]
typeServices       = Dict[str,typeServiceList]

dHelperBouquets = OrderedDict()

'''
<root>
  <repositorymanager>
    <entry>
      <name>LG WebOS Helper Script</name>
      <description language='English'>LG WebOS Helper Script (for LG TVs)</description>
      <description language='German'>LG WebOS Hilfs - Skript (Für LG Fernseher)</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/helper/helper_lgwebos</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/helper_lgwebos.zip</sourcefile>
          <targetpath>scripts/helper</targetpath>
        </source>
      </sources>
      <dependencies>
      <dependency>
        <type>scripts</type>
        <name>TV Helper Script</name>
       </dependency>
    </dependencies>
     <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

class cScript(cBaseScript):
    """
    WikiDoc:Doc
    WikiDoc:Context:Scripts
    WikiDoc:Page:Scripts-helper_enigma
    WikiDoc:TOCTitle:Helper Script Autoconfig LGTV channels
    = LGTV Helper =

    This is a helper script for LGTV commands
    <div style="overflow:auto;">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |-
    |cmd_type
    |The requested helper function: can be "parse_services","get_channelreference" or "assign_channels"
    |-
    |resultvar
    |for "parse_services": The name of the var which holds the servielist to parse. Not the result itself
    |-
    |definitionalias
    |For assign_channels: The alias name of the TV Template definition
    |-
    |interface
    |For assign_channels, parse_services: The interface name for the LGTV Control
    |-
    |configname
    |For assign_channels, parse_services: The config name for the LGTV Control
    |-
    |force
    |For assign_channels: 0/1 Replace all (1) of only unconfigured channels (with name "discover")
    |-
    |retvar
    |for get_channelreference: The var name for the result (the reference)
    |-
    |channelnum
    |for get_channelreference: The channelnum to get the reference for
    |-
    |logopackfoldername
    |For assign_channels: the name of the folder (only the folder name, not the fullpath) in "recources" , below "tvlogos"
    |}</div>

    Remarks:
    "parse_services": Needs to done first, Reads all services for a specific LG TV into the script
    "get_channelreference": Will return the channel reference for a channel number
    "assign_channels": Sets the TV Logos for the parsed channels

    WikiDoc:End
    """

    def __init__(self):
        super().__init__()
        self.uType:str                  = 'HELPERS'
        self.uIniFileLocation:str       = 'none'
        self.dServices                  = {}
        self.dMovies:typeMovieList      = {}

    def Init(self, uObjectName: str, oFnObject: Union[cFileName, None] = None) -> None:
        """ Main Init, loads the Enigma Script"""
        super().Init(uObjectName= uObjectName,oFnObject=oFnObject)

    def RunScript(self, *args, **kwargs) -> Union[Dict,None]:
        """ Main Entry point, parses the cmd_type and calls the relevant functions """
        super().RunScript(*args, **kwargs)
        uCmdType:str
        try:
            if 'cmd_type' in kwargs:
                uCmdType = kwargs['cmd_type']
                if uCmdType == 'parse_services':
                    return self.ParseServices(**kwargs)
                if uCmdType == 'get_channelreference':
                    self.GetChannelReference(**kwargs)
                    return None
                if uCmdType == 'assign_channels':
                    self.AssignChannels(**kwargs)
                    return None
            return None
        except Exception as e:
            self.ShowError(uMsg='Can\'t run LG TV Helper script, invalid parameter',uParConfigName=self.uConfigName,oException=e)
            return {"ret":1}

    def AssignChannels(self, **kwargs) -> None:
        """
        Sets the TV Logos for the parsed channels

        :param kwargs: argument dic, need to have definitionalias, interface, configname, force
        """
        uAlias:str                      = ReplaceVars(kwargs['definitionalias'])
        uInterfaceName:str              = ReplaceVars(kwargs['interface'])
        uConfigName:str                 = ReplaceVars(kwargs['configname'])
        uLogoPackFolderName             = ReplaceVars(kwargs['logopackfoldername'])
        bForce:bool                     = ReplaceVars(kwargs['force'])!='0'
        AssignChannelsSub(dServices=self.dServices,uInterfaceName=uInterfaceName,uConfigName=uConfigName,uAlias=uAlias,uLogoPackFolderName=uLogoPackFolderName, bForce=bForce, iMaxBouquets=9, iMaxChannelsPerBouquets=27)
        return None

    def GetChannelReference(self, **kwargs) -> None:
        """
        Will return the channel reference for a channel number

        :param kwargs: argument dic, need to have retvar, channelnum, interface, configname
        """
        uDstVarName     = kwargs['retvar']
        uChannelNum     = kwargs['channelnum']
        uInterfaceName  = ReplaceVars(kwargs['interface'])
        uConfigName     = ReplaceVars(kwargs['configname'])
        GetChannelReferenceSub(dServices=self.dServices, uInterfaceName=uInterfaceName, uConfigName=uConfigName, uChannelNum=uChannelNum, uDstVarName=uDstVarName)
        return None

    def ParseServices(self, **kwargs) -> Dict:
        """
        Needs to done first, Reads all services for a specific LG TV into the script

        :param kwargs: argument dic, need to have resultvar, interface, configname
        :return: Dict ret: 0 or 1 : 1=success
        """
        try:
            uResultVar:str                  = kwargs['resultvar']
            uInterfaceName:str              = ReplaceVars(kwargs['interface'])
            uConfigName:str                 = ReplaceVars(kwargs['configname'])

            oInterFace:cBaseInterFace       = Globals.oInterFaces.GetInterface(uInterfaceName)
            oSetting:cBaseInterFaceSettings = oInterFace.GetSettingObjectForConfigName(uConfigName=uConfigName)
            uContext:str                    = oSetting.uContext
            dDicBouquet:Dict

            self.ShowInfo(uMsg='Parsing Services into '+uContext)

            if self.dServices.get(uContext) is not None:
                return {'ret':1}

            uContent:str = GetVar(uResultVar)
            uContent = EscapeUnicode(uContent)

            iBouquetNum:int = 0  # Order Number of the Channel
            iBouquetChannelNum:int
            uBouquetName:str
            iChannelNum:int = 0  # Absolute Channel num, through all Bouquets
            uReference:str
            uChannelName:str
            dChannel:Dict
            dServices:Dict
            dHelperBouquets={}
            self.dServices[uContext] = {}
            self.dServices[uContext]['Bouquets'] = []

            if uContent:
                aContent=ToList(uContent)
                dChannels:typeChannels              = {} # Bouquet independent list of all channels
                aBouquets:typeBouquetsList          = [] # List of all bouquets as dBouquetDetails
                dBouquetDetails: Optional[typeBouquetDetails]  # Element to decribe a single bouquet (number , name, containing channels)
                dBouquetChannels: typeBouquetChannels = {}  # Dict of all channels in a single bouquet, index is Bouquechannelnum
                iBouquetChannelNum = 0


                for dChannel in aContent:
                    if dChannel.get("TV",False):
                        aBouquetNames = dChannel.get('favoriteGroup')
                        if aBouquetNames==[]:
                            aBouquetNames=['Default']
                        for uBouquetName in aBouquetNames:
                            dBouquetDetails = dHelperBouquets.get(uBouquetName,None)
                            if dBouquetDetails is None:
                                dBouquetDetails: typeBouquetDetails = {}
                                dBouquetDetails['Channels']   = {}
                                dBouquetDetails['Name']       = ''
                                dBouquetDetails['BouquetNum'] = 0
                            if dHelperBouquets.get(uBouquetName) is not None:
                                iBouquetChannelNum=len(dHelperBouquets[uBouquetName]['Channels'])
                            else:
                                iBouquetChannelNum=0
                            dSingleChannel: typeSingleChannel = {}
                            iChannelNum += 1  # absolute channel num within all bouquets
                            iBouquetChannelNum += 1  # relative channel num in bouquet
                            uReference = dChannel.get("channelId",'NoName')
                            uChannelName = dChannel.get("channelName",'NoName' + str(iChannelNum))
                            dSingleChannel['ChannelName'] = uChannelName
                            dSingleChannel['Reference'] = uReference
                            dSingleChannel['ChannelNum'] = iChannelNum
                            dSingleChannel['BouquetChannelNum'] = iBouquetChannelNum
                            dBouquetDetails['Channels'][iBouquetChannelNum] = dSingleChannel
                            dChannels[iChannelNum] = dSingleChannel
                            dBouquetDetails['Name']       = uBouquetName
                            if dHelperBouquets.get(uBouquetName) is not None:
                                iBouquetNum=dHelperBouquets[uBouquetName]['BouquetNum']
                            else:
                                iBouquetNum= len(dHelperBouquets)+1
                            dBouquetDetails['BouquetNum'] = iBouquetNum
                            dHelperBouquets[uBouquetName] = dBouquetDetails

                self.dServices[uContext] = {}
                self.dServices[uContext]['Bouquets'] = []
                for dBouqetDetailTmp in dHelperBouquets.values():
                    if dBouqetDetailTmp['Name'] != 'Default':
                        self.dServices[uContext]['Bouquets'].append(dBouqetDetailTmp)
                if dHelperBouquets.get('Default',None) is not None:
                    self.dServices[uContext]['Bouquets'].append(dHelperBouquets['Default'])
                self.dServices[uContext]['Channels']=dChannels
                return {'ret':1}
            else:
                self.ShowError(uMsg='No Services Data in Source Var:'+uResultVar)
        except Exception as e:
            self.ShowError(uMsg='Can\'t parse services, invalid Dict', uParConfigName=self.uConfigName, oException=e)
        return {"ret":0}

