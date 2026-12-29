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

from __future__                             import annotations
from typing                                 import Dict
from typing                                 import Union
from ORCA.scripts.BaseScript                import cBaseScript
from ORCA.utils.FileName                    import cFileName

'''
<root>
  <repositorymanager>
    <entry>
      <name>TV Helper Script</name>
      <description language='English'>TV Helper Module (internal)</description>
      <description language='German'>TV Hilfs - Module (internal)</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/common_modules</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/common_modules.zip</sourcefile>
          <targetpath>scripts</targetpath>
        </source>
      </sources>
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
    WikiDoc:Page:Scripts-tv-channels
    WikiDoc:TOCTitle:Helper Script for TV-Channels
    = TV Channels Helper Class=

    Internal class, not to use directcly

    WikiDoc:End
    """

    '''
    <root>
      <repositorymanager>
        <entry>
          <name>Common Modules Script</name>
          <description language='English'>Common Modules Scripts (internal)</description>
          <description language='German'>Gemeinsamme Module Scripts(internal)</description>
          <author>Carsten Thielepape</author>
          <version>7.0.0</version>
          <minorcaversion>7.0.0</minorcaversion>
          <skip>0</skip>
          <sources>
            <source>
              <local>$var(APPLICATIONPATH)/scripts/common_modules</local>
              <sourcefile>$var(REPOSITORYWWWPATH)/scripts/common_modules.zip</sourcefile>
              <targetpath>scripts/common_modules</targetpath>
            </source>
          </sources>
          <skipfiles>
          </skipfiles>
        </entry>
      </repositorymanager>
    </root>
    '''

    def __init__(self):
        super().__init__()
        self.uType:str                  = 'COMMON_MODULES'
        self.uIniFileLocation:str       = 'none'

    def Init(self, uObjectName: str, oFnObject: Union[cFileName, None] = None) -> None:
        """ Main Init, loads the Enigma Script"""
        super().Init(uObjectName= uObjectName,oFnObject=oFnObject)

    def RunScript(self, *args, **kwargs) -> Union[Dict,None]:
        """ Main Entry point, parses the cmd_type and calls the relevant functions """
        return None
