# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from datetime                              import datetime
from kivy.config                           import ConfigParser as OrcaConfigParser

from ORCA.Globals                          import Globals
from ORCA.action.Actions                   import cActions
from ORCA.action.Events                    import cEvents
from ORCA.definition.Definitions           import cDefinitions
from ORCA.download.DownLoadSettings        import cDownLoad_Settings
from ORCA.interfaces.Interfaces            import cInterFaces
from ORCA.scripts.Scripts                  import cScripts
from ORCA.utils.CheckPermissions           import cCheckPermissions
from ORCA.utils.International              import cLanguage
from ORCA.utils.ModuleLoader               import cModuleLoader
from ORCA.utils.Network                    import cWaitForConnectivity
from ORCA.utils.NetworkDetails             import cNetworkDetails
from ORCA.utils.Notifications              import cNotifications
from ORCA.utils.Parameter                  import cParameter
from ORCA.utils.Persistence                import cPersistence
from ORCA.utils.platform                   import OS_Platform
from ORCA.utils.platform                   import OS_GetWindowSize
from ORCA.utils.platform                   import OS_MakeFullScreen
from ORCA.utils.Rotation                   import cRotationLayer
from ORCA.utils.Sound                      import cSound
from ORCA.utils.typeconvert                import ToIntVersion
from ORCA.utils.typeconvert                import ToUnicode
from ORCA.vars.Access                      import SetVar


def Globals_InitObjects(*,oApp):
    Globals.oApp                                       = oApp
    Globals.uVersion                                   = Globals.oApp.sVersion
    Globals.iVersion                                   = ToIntVersion(Globals.uVersion)      # string of App Version
    Globals.uBranch                                    = Globals.oApp.sBranch
    Globals.uPlatform                                  = OS_Platform()  # The used Platform
    Globals.oParameter                                 = cParameter()             # Object for Commandline and Environment Parameter
    Globals.aRepNames                                  = [  ('$lvar(683)', 'definitions'),
                                                            ('$lvar(690)', 'wizard templates'),
                                                            ('$lvar(684)', 'codesets'),
                                                            ('$lvar(685)', 'skins'),
                                                            ('$lvar(686)', 'interfaces'),
                                                            ('$lvar(730)', 'scripts'),
                                                            ('$lvar(687)', 'languages'),
                                                            ('$lvar(689)', 'sounds'),
                                                            ('$lvar(691)', 'fonts'),
                                                            ('$lvar(688)', 'others')]


    Globals.oModuleLoader = cModuleLoader()
    Globals.oOrcaConfigParser = OrcaConfigParser()
    Globals.oDefinitionConfigParser = OrcaConfigParser()
    Globals.oActions = cActions()
    Globals.oCheckPermissions = cCheckPermissions()  # Object for checking, if we have permissions
    Globals.oDefinitions = cDefinitions()  # Object which holds all loaded definitions
    Globals.oDownLoadSettings = cDownLoad_Settings()  # Object, for managing the settings dialog for download repositories
    Globals.oNotifications = cNotifications()
    Globals.oPersistence = cPersistence()
    Globals.oRotation = cRotationLayer()
    Globals.oLanguage = cLanguage()
    Globals.oScripts = cScripts()  # Object which holds all scripts
    Globals.oSound = cSound()
    Globals.oInterFaces = cInterFaces()  # Object which holds all Interfaces
    Globals.oWaitForConnectivity = cWaitForConnectivity()  # Object for checking, if we have network access
    Globals.oEvents = cEvents()

    SetVar(uVarName='REPVERSION', oVarValue=ToUnicode(Globals.iVersion))
    SetVar(uVarName='WAITFORROTATION', oVarValue='0')
    Globals.oWaitZeroTime  = datetime(1900,1,1,0,0,0,0)
    Globals.oWaitStartTime = Globals.oWaitZeroTime
    Globals.oWaitEndTime   = Globals.oWaitZeroTime
    # OS_MakeFullScreen()
    OS_GetWindowSize()
    Globals.oNetworkDetails = cNetworkDetails()

def Globals_InitRootDirs() -> None:
    """
    inits and creates the core pathes
    """

    Globals.oPathResources = Globals.oPathRoot + 'resources'
    Globals.oPathInterface = Globals.oPathRoot + 'interfaces'
    Globals.oPathAction = Globals.oPathRoot + 'actions'
    Globals.oPathCodesets = Globals.oPathRoot + 'codesets'
    Globals.oPathSoundsRoot = Globals.oPathRoot + 'sounds'
    if str(Globals.oParameter.oPathTmp):
        Globals.oPathTmp = Globals.oParameter.oPathTmp
    else:
        Globals.oPathTmp = Globals.oPathRoot + 'tmp'

    Globals.oPathDefinitionRoot = Globals.oPathRoot + 'definitions'
    Globals.oPathSharedDocuments = Globals.oPathDefinitionRoot + 'shared_documents'
    Globals.oPathSkinRoot = Globals.oPathRoot + 'skins'
    Globals.oPathScripts = Globals.oPathRoot + 'scripts'
    Globals.oPathLanguageRoot = Globals.oPathRoot + 'languages'
    oPathGlobalSettings = Globals.oPathRoot + 'globalsettings'
    Globals.oPathGlobalSettingsScripts = oPathGlobalSettings + 'scripts'
    Globals.oPathGlobalSettingsInterfaces = oPathGlobalSettings + 'interfaces'
    Globals.oPathTVLogos = Globals.oPathResources + 'tvlogos'
    Globals.oPathWizardTemplates = Globals.oPathRoot + 'wizard templates'
    Globals.oPathTmp.Create()
    Globals.oPathInterface.Create()
    Globals.oPathResources.Create()
    Globals.oPathCodesets.Create()
    Globals.oPathSoundsRoot.Create()
    Globals.oPathAction.Create()
    Globals.oPathSkinRoot.Create()
    Globals.oPathScripts.Create()
    Globals.oPathDefinitionRoot.Create()
    Globals.oPathSharedDocuments.Create()
    Globals.oPathLanguageRoot.Create()
    Globals.oPathWizardTemplates.Create()
    oPathGlobalSettings.Create()
    Globals.oPathGlobalSettingsScripts.Create()
    Globals.oPathGlobalSettingsInterfaces.Create()

    (Globals.oPathSharedDocuments + 'actions').Create()
