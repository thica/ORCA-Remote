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
from typing                                 import Optional

import sys
import argparse
from kivy                                   import Logger
from ORCA.Globals                           import Globals
sys.path.append(str(Globals.oScripts.dScriptPathList['tool_repositorymanager']))

from ORCA.scripts.Scripts                   import cScriptSettingPlugin
from ORCA.scripts.BaseScriptSettings        import cBaseScriptSettings
from ORCA.scripttemplates.Template_Tools    import cToolsTemplate
from ORCA.vars.Replace                      import ReplaceVars
from ORCA.vars.Access                       import SetVar
from ORCA.utils.typeconvert                 import ToBool
from ORCA.utils.typeconvert                 import ToList
from ORCA.utils.Parameter                   import cParameter
from ORCA.utils.Parameter                   import cParserAction
from ORCA.vars.Helpers                      import GetEnvVar
from ORCA.utils.DetectUrlType               import DetectUrlType
from ORCA.utils.DetectUrlType               import eAddressType


if TYPE_CHECKING:
    from scripts.tools.tool_repositorymanager.RepManager import RepositoryManager
    from scripts.tools.tool_repositorymanager.RepManager import RepositoryManagerRefreshPicons
    from scripts.tools.tool_repositorymanager.RepManager import CreateRepVarArray
    from ORCA.utils.Path import cPath
else:
    from typing import TypeVar

    # noinspection PyUnresolvedReferences
    from RepManager import RepositoryManager
    # noinspection PyUnresolvedReferences
    from RepManager import CreateRepVarArray
    # noinspection PyUnresolvedReferences
    from RepManager import RepositoryManagerRefreshPicons

    cPath = TypeVar('cPath')

'''
<root>
  <repositorymanager>
    <entry>
      <name>Tool Repositorymanager</name>
      <description language='English'>Tool to write the repository (internal tool)</description>
      <description language='German'>Tool um ein repository zu schreiben (internes Tool)</description>
      <author>Carsten Thielepape</author>
      <version>7.0.0</version>
      <minorcaversion>7.0.0</minorcaversion>
      <skip>0</skip>
      <sources>
        <source>
          <local>$var(APPLICATIONPATH)/scripts/tools/tool_repositorymanager</local>
          <sourcefile>$var(REPOSITORYWWWPATH)/scripts/tool_repositorymanager.zip</sourcefile>
          <targetpath>scripts/tools</targetpath>
        </source>
      </sources>
      <skipfiles>
      </skipfiles>
    </entry>
  </repositorymanager>
</root>
'''

# Zuordnung Variablenname -> Attribut in aIniSettings
dRepManVarMapping: Dict[str, str] = {
    'REPOSITORYWWWPATH': 'uWWWServerPath',
    'REPMAN_WWWPATH': 'uWWWServerPath',
    'REPMAN_FTPSERVER': 'uHost',
    'REPMAN_FTPPATH': 'uFTPPath',
    'REPMAN_FTPUSER': 'uUser',
    'REPMAN_FTPPASSWORD': 'uPassword',
    'REPMAN_GITHUBSERVER': 'uGithubServer',
    'REPMAN_GITHUBTOKEN': 'uGithubToken',
    'REPMAN_GITHUBPATH': 'uGithubPath',
}

# Zuordnung Plattform -> Attribut in aIniSettings
dRepSourceAttrByPlatform: Dict[str, str] = {
    'linux': 'oPathRepSource_linux',
    'win': 'oPathRepSource_win',
    'android': 'oPathRepSource_android',
    'ios': 'oPathRepSource_ios',
    'macosx': 'oPathRepSource_macosx',
}


# noinspection PyUnusedLocal
class cScript(cToolsTemplate):
    """
    WikiDoc:Doc
    WikiDoc:Context:Scripts
    WikiDoc:Page:Scripts-tools_repositorymanager
    WikiDoc:TOCTitle:Script Tools Repository Manager
    = Tool to write the repository =

    This (internal) tool writes the repository to the ORCA server. (do not try it yourself)
    <div style="overflow:auto; ">
    {| class="wikitable"
    ! align="left" | Attribute
    ! align="left" | Description
    |}</div>

    WikiDoc:End
    """

    class cScriptSettings(cBaseScriptSettings):
        def __init__(self, oScript: cScript):
            super().__init__(oScript)
            uVersion: str = str(Globals.iVersion)
            self.aIniSettings.uHost = oScript.oEnvParameter.uFTPServer
            self.aIniSettings.uUser = oScript.oEnvParameter.uFTPUser
            self.aIniSettings.uPassword = oScript.oEnvParameter.uFTPPassword
            self.aIniSettings.uFTPPath = oScript.oEnvParameter.uFTPServerPath.replace(uVersion, "$var(REPVERSION)")
            self.aIniSettings.uWWWServerPath = oScript.oEnvParameter.uWWWServerPath.replace(uVersion, "$var(REPVERSION)")
            self.aIniSettings.bFTPSSL = ToBool(oScript.oEnvParameter.uFTPSSL)

            self.aIniSettings.uGithubServer = oScript.oEnvParameter.uGithubServer
            self.aIniSettings.uGithubToken = oScript.oEnvParameter.uGithubToken
            self.aIniSettings.uGithubPath = oScript.oEnvParameter.uGithubServerPath.replace(uVersion, "$var(REPVERSION)")
            self.aIniSettings.oPathRepSource = oScript.oEnvParameter.oPathRepSource
            self.aIniSettings.uWWWGithubServerPath = oScript.oEnvParameter.uWWWGithubServerPath.replace(uVersion, "$var(REPVERSION)")

            self.aIniSettings.oPathRepSource_win        = oScript.oEnvParameter.oPathRepSource
            self.aIniSettings.oPathRepSource_linux      = oScript.oEnvParameter.oPathRepSource
            self.aIniSettings.oPathRepSource_android    = oScript.oEnvParameter.oPathRepSource
            self.aIniSettings.oPathRepSource_ios        = oScript.oEnvParameter.oPathRepSource
            self.aIniSettings.oPathRepSource_macosx     = oScript.oEnvParameter.oPathRepSource

        def WriteConfigToIniFile(self) -> None:
            # this avoids, that the Ini file will be changed from given command line / environment settings
            # nevertheless, once changes have been writen to the ini file, they will be used , regardless of any env / commandline parameter
            pass

    class cScriptParameter(cParameter):
        def AddParameter(self, oParser: argparse.ArgumentParser) -> None:
            oParser.add_argument('--ftpserver',         default=GetEnvVar('ORCAFTPSERVER'),         action=cParserAction, oParameter=self, dest="uFTPServer",               help='Set the FTP Server address for the repository manager (can be passed as ORCAFTPSERVER environment var)')
            oParser.add_argument('--ftpserverpath',     default=GetEnvVar('ORCAFTPSERVERPATH'),     action=cParserAction, oParameter=self, dest="uFTPServerPath",           help='Set the FTP Server path for the repository manager (can be passed as ORCAFTPSERVERPATH environment var)')
            oParser.add_argument('--ftpuser',           default=GetEnvVar('ORCAFTPUSER'),           action=cParserAction, oParameter=self, dest="uFTPUser",                 help='Set the username for the FTP Server for the repository manager (can be passed as ORCAFTPUSER environment var)')
            oParser.add_argument('--ftppassword',       default=GetEnvVar('ORCAFTPPW'),             action=cParserAction, oParameter=self, dest="uFTPPassword",             help='Set the password for the FTP Server for the repository manager (can be passed as ORCAFTPPW environment var)')
            oParser.add_argument('--ftpssl',            default=GetEnvVar('ORCAFTPSSL'),            action=cParserAction, oParameter=self, dest="uFTPSSL",                  help='Flag 0/1 to use SSL to connect to the FTP server (can be passed as ORCAFTPSSL environment var)')
            oParser.add_argument('--repsourcepath',     default=GetEnvVar('ORCAREPSOURCEPATH', str(Globals.oPathRoot)), action=cParserAction, oParameter=self, dest="oPathRepSource", help='Changes the path for repository manager where to find the repositry files to upload (can be passed as ORCAREPSOURCEPATH environment var)')
            oParser.add_argument('--wwwserverpath',     default=GetEnvVar('ORCAWWWSERVERPATH'),     action=cParserAction, oParameter=self, dest="uWWWServerPath",           help='Set the WWW Server path for the repository manager  (can be passed as ORCAWWWSERVERPATH environment var)')

            oParser.add_argument('--githubserver',      default=GetEnvVar('ORCAGITHUBSERVER'),      action=cParserAction, oParameter=self, dest="uGithubServer",            help='Set the Github Server address for the repository manager (can be passed as ORCAGITHUBSERVER environment var)')
            oParser.add_argument('--githubserverpath',  default=GetEnvVar('ORCAGITHUBSERVERPATH'),  action=cParserAction, oParameter=self, dest="uGithubServerPath",        help='Set the Github Server path for the repository manager (can be passed as ORCAGITHUBSERVERPATH environment var)')
            oParser.add_argument('--githubtoken',       default=GetEnvVar('ORCAGITHUBTOKEN'),       action=cParserAction, oParameter=self, dest="uGithubToken",             help='Set the upload token for the Github Server for the repository manager (can be passed as ORCAGITHUBTOKEN environment var)')
            # oParser.add_argument('--repsourcepath', default=GetEnvVar('ORCAREPSOURCEPATH', str(Globals.oPathRoot)), action=cParserAction, oParameter=self, dest="oPathRepSource", help='Changes the path for repository manager where to find the repositry files to upload (can be passed as ORCAREPSOURCEPATH environment var)')
            oParser.add_argument('--wwwgithubserverpath', default=GetEnvVar('ORCAWWWGITHUBSERVERPATH'), action=cParserAction, oParameter=self, dest="uWWWGithubServerPath", help='Set the Github Server path for the repository manager  (can be passed as ORCAWWWGITHUBSERVERPATH environment var)')

    def __init__(self):
        cToolsTemplate.__init__(self)
        self.uSubType = 'REPOSITORY'
        self.uSortOrder = 'auto'
        self.uSettingSection = 'tools'
        self.uSettingTitle = 'Repository Manager'
        self.oEnvParameter = self.cScriptParameter()

    def Init(self, uObjectName: str, uScriptFile: str = '') -> Dict:
        """
        Init function for the script

        :param str uObjectName: The name of the script (to be passed to all scripts)
        :param str uScriptFile: The file of the script (to be passed to all scripts)
        """

        super().Init(uObjectName=uObjectName, oFnObject=uScriptFile)
        self.oObjectConfig.dDefaultSettings['User']['active'] = 'enabled'
        self.oObjectConfig.dDefaultSettings['Password']['active'] = 'enabled'
        self.oObjectConfig.dDefaultSettings['Host']['active'] = 'enabled'
        return {}

    def RunScript(self, *args, **kwargs) -> None:
        super().RunScript(*args, **kwargs)
        # cToolsTemplate.RunScript(self,*args, **kwargs)
        if kwargs.get('caller') == 'settings' or kwargs.get('caller') == 'action':
            self.StartRepositoryManager(self, *args, **kwargs)

    def PrepareRepositoryEnvironment(self, uConfigName: Optional[str] = None) -> cPath:
        """ Setzt die Repository-Variablen und liefert den plattformabhängigen Quellpfad (wiederverwendbar) """
        oSetting: cBaseScriptSettings = self.GetSettingObjectForConfigName(uConfigName=uConfigName or self.uConfigName)
        oIni = oSetting.aIniSettings

        for uVarName, uAttrName in dRepManVarMapping.items():
            SetVar(uVarName=uVarName, oVarValue=getattr(oIni, uAttrName))
        SetVar(uVarName='REPMAN_FTPSSL', oVarValue='1' if oIni.bFTPSSL else '0')

        uAttrName: Optional[str] = dRepSourceAttrByPlatform.get(Globals.uPlatform)
        if uAttrName is None:
            return self.oEnvParameter.oPathRepSource
        return getattr(oIni, uAttrName)

    def StartRepositoryManager(self, *args, **kwargs) -> None:

        oSetting: cBaseScriptSettings = self.GetSettingObjectForConfigName(uConfigName=self.uConfigName)
        eRepType: eAddressType
        uRepType: str
        aTarget:List[str] = ToList(oSetting.aIniSettings.uDestinations)

        for uRep in Globals.aRepositories:
            # unused repository slots are empty
            if uRep == '':
                continue
            eRepType, uRepType = DetectUrlType(uRep)
            oPathRepSource = self.PrepareRepositoryEnvironment()
            SetVar(uVarName='REPOSITORYWWWPATH', oVarValue=uRep)
            match eRepType:
                case eAddressType.GITHUB | eAddressType.HTTP:
                    RepositoryManager(oPathRepSource=oPathRepSource, uTarget=uRepType.upper())
                case _:
                    Logger.error(f'StartRepositoryManager: Unknown repository type [{uRep}]')



    def RefreshPicons(self, *args, **kwargs) -> None:

        oSetting: cBaseScriptSettings = self.GetSettingObjectForConfigName(uConfigName=self.uConfigName)
        eRepType: eAddressType
        uRepType: str
        aTarget:List[str] = ToList(oSetting.aIniSettings.uDestinations)

        for uRep in Globals.aRepositories:
            # unused repository slots are empty
            if uRep == '':
                continue
            eRepType, uRepType = DetectUrlType(uRep)
            oPathRepSource = self.PrepareRepositoryEnvironment()
            SetVar(uVarName='REPOSITORYWWWPATH', oVarValue=uRep)
            match eRepType:
                case eAddressType.GITHUB | eAddressType.HTTP:
                    RepositoryManagerRefreshPicons( oPathRepSource=oPathRepSource, uTarget=uRepType.upper())
                case _:
                    Logger.error(f'RefreshPicons: Unknown repository type [{uRep}]')

    # noinspection PyMethodMayBeStatic
    def CreateVarArray(self, *args, **kwargs) -> None:
        uBaseLocalDir = ReplaceVars(kwargs.get('baselocaldir', str(Globals.oPathTmp + 'RepManager')))
        CreateRepVarArray(uBaseLocalDir)

    def Register(self, *args, **kwargs) -> Dict:
        cToolsTemplate.Register(self, *args, **kwargs)
        Globals.oNotifications.RegisterNotification(uNotification='repositorymanager-startscript', fNotifyFunction=self.StartRepositoryManager, uDescription="Start Script Repository Manager")
        Globals.oNotifications.RegisterNotification(uNotification='repositorymanager-createvararray', fNotifyFunction=self.CreateVarArray, uDescription="Script Repository Manager: Create Repository")
        Globals.oNotifications.RegisterNotification(uNotification='repositorymanager-refreshpicons', fNotifyFunction=self.RefreshPicons, uDescription="Script Repository Manager: Refresh Picons")

        oScriptSettingPlugin: cScriptSettingPlugin = cScriptSettingPlugin()
        oScriptSettingPlugin.uScriptName = self.uObjectName
        oScriptSettingPlugin.uSettingName = 'TOOLS'
        oScriptSettingPlugin.uSettingPage = '$lvar(699)'
        oScriptSettingPlugin.uSettingTitle = '$lvar(SCRIPT_TOOLS_REPMANAGER_4)'
        oScriptSettingPlugin.aSettingJson = [   '{"type": "buttons","title": "$lvar(SCRIPT_TOOLS_REPMANAGER_1)", "desc": "$lvar(SCRIPT_TOOLS_REPMANAGER_2)", "section": "ORCA","key": "button_notification",   "buttons":[{"title":"$lvar(SCRIPT_TOOLS_REPMANAGER_3)",  "id":"button_notification_repositorymanager-startscript"}]},'
                                                '{"type": "buttons","title": "$lvar(SCRIPT_TOOLS_REPMANAGER_13)","desc": "$lvar(SCRIPT_TOOLS_REPMANAGER_14)","section": "ORCA","key": "button_notification",   "buttons":[{"title":"$lvar(SCRIPT_TOOLS_REPMANAGER_15)",  "id":"button_notification_repositorymanager-refreshpicons"}]}' ]
        Globals.oScripts.RegisterScriptInSetting(uScriptName=self.uObjectName, oScriptSettingPlugin=oScriptSettingPlugin)
        return {}


    def GetConfigJSON(self) -> Dict:
        dRet: Dict = super().GetConfigJSON()
        dAdd: Dict[str, Dict] = {
                                    'FTP_Title':                          {'type': "title",     'active': 'enabled', 'order': 20, "title": "FTP"},
                                    'FTPPath':                            {'type': 'varstring', 'active': 'enabled', 'order': 21, 'title':  '$lvar(SCRIPT_TOOLS_REPMANAGER_5)',                         'desc': '$lvar(SCRIPT_TOOLS_REPMANAGER_6)',  'key':  'FTPPath',                             'default': self.oEnvParameter.uFTPServerPath,               'section': '$var(ObjectConfigSection)'},
                                    'FTPSSL':                             {'type': 'bool',      'active': 'enabled', 'order': 22, 'title':  '$lvar(SCRIPT_TOOLS_REPMANAGER_7)',                         'desc': '$lvar(SCRIPT_TOOLS_REPMANAGER_8)',  'key':  'FTPSSL',                              'default': ToBool(self.oEnvParameter.uFTPSSL),              'section': '$var(ObjectConfigSection)'},
                                    'WWWServerPath':                      {'type': 'varstring', 'active': 'enabled', 'order': 23, 'title':  '$lvar(SCRIPT_TOOLS_REPMANAGER_11)',                        'desc': '$lvar(SCRIPT_TOOLS_REPMANAGER_12)', 'key':  'WWWServerPath',                       'default': self.oEnvParameter.uWWWServerPath,               'section': '$var(ObjectConfigSection)'},
                                    f'PathRepSource_{Globals.uPlatform}': {'type': 'path',      'active': 'enabled', 'order': 24, 'title': f'$lvar(SCRIPT_TOOLS_REPMANAGER_9) ({Globals.uPlatform})',   'desc': '$lvar(SCRIPT_TOOLS_REPMANAGER_10)', 'key': f'PathRepSource_{Globals.uPlatform}', 'default': self.oEnvParameter.oPathRepSource.unixstring, 'section': '$var(ObjectConfigSection)'},
                                    'Github_Title':                       {'type': "title",     'active': 'enabled', 'order': 30, "title": "Github"},
                                    'GithubPath':                         {'type': 'varstring', 'active': 'enabled', 'order': 31, 'title':  'Github $lvar(SCRIPT_TOOLS_REPMANAGER_5)',                  'desc': 'Github $lvar(SCRIPT_TOOLS_REPMANAGER_6)', 'key': 'GithubPath', 'default': self.oEnvParameter.uGithubServerPath,      'section': '$var(ObjectConfigSection)'},
                                    'GithubToken':                        {'type': 'varstring', 'active': 'enabled', 'order': 32, 'title': 'Github Token',                                              'desc': 'Github $lvar(SCRIPT_TOOLS_REPMANAGER_6)', 'key': 'GithubToken', 'default': "abcdefg", 'section': '$var(ObjectConfigSection)'},
                                    'WWWGithubServerPath':                {'type': 'varstring', 'active': 'enabled', 'order': 33, 'title':  'Github $lvar(SCRIPT_TOOLS_REPMANAGER_11)',                 'desc': 'Github $lvar(SCRIPT_TOOLS_REPMANAGER_12)', 'key': 'WWWGithubServerPath', 'default': self.oEnvParameter.uWWWGithubServerPath,                   'section': '$var(ObjectConfigSection)'},
                                    'RepositoryType':                     {'type': 'scrolloptions', 'active': 'enabled', 'order': 34, 'title': 'Destinations',                                          'desc': 'Destinations for the repository Manager', 'key': 'Destinations', 'default': "['Github']", 'options': ['Github','FTP'],'section': '$var(ObjectConfigSection)','multiselect': '1'}}
        dRet.update(dAdd)
        return dRet
