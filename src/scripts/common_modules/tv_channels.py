# -*- coding: utf-8 -*-

#  Copyright (c) 2025. Lorem ipsum dolor sit amet, consectetur adipiscing elit.
#  Morbi non lorem porttitor neque feugiat blandit. Ut vitae ipsum eget quam lacinia accumsan.
#  Etiam sed turpis ac ipsum condimentum fringilla. Maecenas magna.
#  Proin dapibus sapien vel ante. Aliquam erat volutpat. Pellentesque sagittis ligula eget metus.
#  Vestibulum commodo. Ut rhoncus gravida arcu.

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
from __future__                     import annotations
from typing                         import TYPE_CHECKING
from typing                         import Dict
from typing                         import List
from typing                         import Union
from urllib.parse                   import quote
from ORCA.utils.LogError            import LogError
from ORCA.vars.Access               import SetVar
from ORCA.vars.Replace              import ReplaceVars
from ORCA.utils.typeconvert         import EscapeUnicode
from ORCA.Globals                   import Globals

if TYPE_CHECKING:
    from ORCA.interfaces.BaseInterface import cBaseInterFace
    from ORCA.interfaces.BaseInterfaceSettings import cBaseInterFaceSettings

typeReference = Dict[str, str]
typeReferences = Dict[str, typeReference]

typeSingleChannel = Dict[str, Union[int, str]]
typeChannels = Dict[int, typeSingleChannel]
typeMoviedetails = Dict[str, str]
typeMovies = Dict[str, typeMoviedetails]
typeMovieList = Dict[str, typeMovies]

typeBouquetChannels = Dict[int, typeSingleChannel]
typeBouquetDetails = Dict[str, Union[typeBouquetChannels, int, str]]
typeBouquetsList = List[typeBouquetDetails]

typeServiceList = Dict[str, Union[typeReferences, typeBouquetsList, Dict]]
typeServices = Dict[str, typeServiceList]


__all__ = ['GetChannelReferenceSub','AssignChannelsSub','GetLogoPack']

def GetChannelReferenceSub(*,uDstVarName:str,uChannelNum:str, uInterfaceName:str, uConfigName:str, dServices: Dict) -> None:
    """
    Will return the channel reference for a channel number

    :param kwargs: argument dic, need to have retvar, channelnum, interface, configname
    """
    uContext: str
    uReference: str

    try:
        oInterFace = Globals.oInterFaces.GetInterface(uInterfaceName)
        oSetting = oInterFace.GetSettingObjectForConfigName(uConfigName=uConfigName)
        uContext = oSetting.uContext
        uChannelNum = ReplaceVars(uOrgIn=uChannelNum, uContext=uContext)
        uReference = quote(dServices[uContext]['Channels'][int(uChannelNum)]['Reference'])
        SetVar(uVarName=uDstVarName, uContext=uContext, oVarValue=uReference)
        return None
    except Exception as e:
        LogError(uMsg=f'Can\'t find channelreference: {uChannelNum}, context: {uContext}', oException=e)

        if not uContext in dServices:
            LogError(uMsg='Context not found, available context:')
            for uKey in dServices:
                LogError(uMsg=uKey)
        else:
            LogError(uMsg='Channel not found, available channels:')
            for iChannelNum in dServices[uContext]['Channels']:
                LogError(uMsg=str(iChannelNum))
        return None

def AssignChannelsSub(*, uAlias:str, uInterfaceName:str, uConfigName:str, uLogoPackFolderName:str, bForce:bool, dServices:Dict, iMaxBouquets:int, iMaxChannelsPerBouquets:int) -> None:
    """
    Sets the TV Logos for the parsed channels
    :param kwargs: argument dic, need to have definitionalias, interface, configname, force
    """
    try:
        oInterFace: cBaseInterFace = Globals.oInterFaces.GetInterface(uInterfaceName)
        oSetting: cBaseInterFaceSettings = oInterFace.GetSettingObjectForConfigName(uConfigName=uConfigName)
        uContext: str = oSetting.uContext
        uSection: str = Globals.uDefinitionName

        iBouquetNumber: int
        uBouquetName: str
        dBouquetDetail: Dict
        uVarName: str
        uVarValue: str
        dChannels: Dict[int, Dict]

        dServices: Dict[str, Union[Dict, List]] = dServices.get(uContext, {})
        aBouquets: typeBouquetsList = dServices.get('Bouquets', [])

        if uLogoPackFolderName == '':
            uLogoPackFolderName = GetLogoPack()

        for dBouquetDetail in aBouquets:

            iBouquetNumber = dBouquetDetail['BouquetNum']
            if iBouquetNumber <= iMaxBouquets:
                uBouquetName = dBouquetDetail['Name']
                uVarName = uAlias + '_bouquet_name[' + str(iBouquetNumber) + ']'
                uVarValue = uBouquetName
                Globals.oDefinitionConfigParser.set(uSection, uVarName, EscapeUnicode(uVarValue))
                SetVar(uVarName=uVarName, oVarValue=uVarValue)
                dChannels = dBouquetDetail.get('Channels', {})
                for iBouquetChannelNum in dChannels:
                    if iBouquetChannelNum <= iMaxChannelsPerBouquets:
                        dChannel = dChannels[iBouquetChannelNum]
                        # uVarName = uAlias + '%s[%d][%d]' % ('_tvlogo', iBouquetNumber, iBouquetChannelNum)
                        uVarName =f'{uAlias}_tvlogo[{iBouquetNumber}][{iBouquetChannelNum}]'
                        if bForce or Globals.oDefinitionConfigParser.get(uSection, uVarName) == 'discover':
                            uVarValue = FindChannelLogo(uChannelName=dChannel['ChannelName'], uReference=dChannel['Reference'], uLogoPackFolderName=uLogoPackFolderName)
                            Globals.oDefinitionConfigParser.set(uSection, uVarName, EscapeUnicode(uVarValue))
                            SetVar(uVarName=uVarName, oVarValue=uVarValue)
                            uVarName = uAlias + '%s[%d][%d]' % ('_tvchannel', iBouquetNumber, iBouquetChannelNum)
                            uVarValue = str(dChannel['ChannelNum'])
                            Globals.oDefinitionConfigParser.set(uSection, uVarName, uVarValue)
                            SetVar(uVarName=uVarName, oVarValue=uVarValue)
        Globals.oDefinitionConfigParser.write()
        return None
    except Exception as e:
        LogError(uMsg='Can\'t assign channel numbers', oException=e)
        return None

def GetLogoPack() -> str:
    """
    Finds the first installed tv-logo pack
    :return: The first installed logo pack name
    """

    if Globals.aLogoPackFolderNames:
        return Globals.aLogoPackFolderNames[0]
    else:
        LogError(uMsg='Script TV-Logos: No TV Logos available')
        return ''


def FindChannelLogo(*,uChannelName:str, uReference:str, uLogoPackFolderName:str) -> str:
    """
    Finds a channel Logo in the list of all logo files

    :param str uChannelName: The name of the channel to look for
    :param str uReference: The SAT Reference
    :param str uLogoPackFolderName: the name of the folder (only the folder name, not the fullpath) in "recources" , below "tvlogos"
    :return: The logo file name (full path), or "text:Channelname" if logo file can't be found
    """

    dRet:Dict

    if uLogoPackFolderName=='':
        uLogoPackFolderName=GetLogoPack()

    kwargs = {'cmd_type': 'get_tvlogofile','channelname':uChannelName,'reference':uReference,'logopackfoldername':uLogoPackFolderName }
    dRet=Globals.oScripts.RunScript('helper_gettvlogo',**kwargs)
    return dRet.get('filename','')
