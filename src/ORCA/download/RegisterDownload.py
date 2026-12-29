# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from ORCA.download.InstalledReps  import cInstalledReps
from ORCA.utils.typeconvert       import ToUnicode

from ORCA.Globals import Globals

__all__ = ['RegisterDownLoad']

def RegisterDownLoad(*,uType:str,uName:str,iVersion:int,uSource:str):
    """ Registers a repository """

    if not uName=='':
        oConfig                = Globals.oOrcaConfigParser
        oInstalledRep          = cInstalledReps()
        oInstalledRep.uType    = uType
        oInstalledRep.uName    = uName
        oInstalledRep.iVersion = iVersion
        oInstalledRep.uSource  = uSource
        uKey                   = f'{oInstalledRep.uType}:{oInstalledRep.uName}'
        Globals.dInstalledReps[uKey]=oInstalledRep

        i=0
        for oInstalledRepKey in Globals.dInstalledReps:
            oInstalledRep=Globals.dInstalledReps[oInstalledRepKey]
            uKey= f'installedrep{i:d}_type'
            oConfig.set('ORCA', uKey, oInstalledRep.uType)
            uKey= f'installedrep{i:d}_name'
            oConfig.set('ORCA', uKey, oInstalledRep.uName)
            uKey= f'installedrep{i:d}_version'
            oConfig.set('ORCA', uKey, ToUnicode(oInstalledRep.iVersion))
            uKey= f'installedrep{i:d}_source'
            oConfig.set('ORCA', uKey, oInstalledRep.uSource)
            i+=1
        oConfig.write()
