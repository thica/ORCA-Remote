# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Union

from ORCA.utils.typeconvert import ToUnicode
from ORCA.utils.typeconvert import ToFloat
from ORCA.utils.typeconvert import ToInt
from ORCA.utils.typeconvert import ToBool
from ORCA.utils.Path        import cPath
from kivy.config            import ConfigParser

__all__ = ['Config_GetDefault_Bool',
           'Config_GetDefault_Str',
           'Config_GetDefault_Float',
           'Config_GetDefault_Int',
           'Config_GetDefault_Path']

def Config_GetDefault_Bool(*,oConfig: ConfigParser, uSection: str, uOption: str, uDefaultValue: str) ->bool:
    return ToBool(Config_GetDefault_Str(oConfig=oConfig,uSection=uSection,uOption=uOption, vDefaultValue=uDefaultValue))

def Config_GetDefault_Float(*,oConfig: ConfigParser, uSection: str, uOption: str, uDefaultValue: str) ->float:
    return ToFloat(Config_GetDefault_Str(oConfig=oConfig,uSection=uSection,uOption=uOption, vDefaultValue=uDefaultValue))

def Config_GetDefault_Int(*,oConfig: ConfigParser, uSection: str, uOption: str, uDefaultValue: str) -> int:
    return ToInt(Config_GetDefault_Str(oConfig=oConfig,uSection=uSection,uOption=uOption, vDefaultValue=uDefaultValue))

def Config_GetDefault_Path(*,oConfig: ConfigParser, uSection: str, uOption: str, uDefaultValue: str) -> cPath:
    return cPath(Config_GetDefault_Str(oConfig=oConfig,uSection=uSection,uOption=uOption, vDefaultValue=uDefaultValue))

def Config_GetDefault_Str(*,oConfig: ConfigParser , uSection: str, uOption: str, vDefaultValue:Union[None,bool,str]) -> str:
    """
    Replacement for the kivy function

    :param oConfig: The configparser object
    :param uSection: The name of the section
    :param uOption: The name of the option
    :param vDefaultValue: The default value. If None and the option does not exist, an empty string is returned and nothing is written to the config
    :return: The value of an ini setting or the default value
    """
    uDefaultValue:str = ''

    if not oConfig.has_section(uSection):
        oConfig.add_section(uSection)
    if not oConfig.has_option(uSection, uOption):
        if vDefaultValue is not None:
            if isinstance(vDefaultValue, bool):
                if vDefaultValue:
                    uDefaultValue = '1'
                else:
                    uDefaultValue = '0'
            else:
                uDefaultValue = vDefaultValue
            oConfig.set(uSection, uOption, uDefaultValue)
        return ToUnicode(uDefaultValue)
    uRetVal: str = ToUnicode(oConfig.get(uSection, uOption))
    return uRetVal
