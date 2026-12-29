# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing             import List
from typing             import Tuple
from typing             import Dict

# noinspection PyUnresolvedReferences
from jnius              import autoclass

from kivy.logger        import Logger

from ORCA.utils.Path    import cPath
from ORCA.vars.Replace  import ReplaceVars
dPlaces:Dict[str,cPath] = {}


def GetAllKnownFolders():

    try:
        Environment = autoclass('android.os.Environment')
        aPlaces:List[Tuple[str,str,str]] = \
            [('$lvar(1200)',Environment.DIRECTORY_DOWNLOADS,'Downloads'),
             ('$lvar(1202)',Environment.DIRECTORY_DOCUMENTS,'Documents'),
             ('$lvar(1205)',Environment.DIRECTORY_MUSIC,'Music'),
             ('$lvar(1203)',Environment.DIRECTORY_PICTURES,'Pictures'),
             ('$lvar(1204)',Environment.DIRECTORY_MOVIES,'Videos'),
            ]
        for tPlace in aPlaces:
            uRetPath = Environment.getExternalStoragePublicDirectory(tPlace[1]).getPath()
            dPlaces[tPlace[0]]=cPath(uRetPath)
            Logger.debug('Android %s Folder = %s' % (tPlace[2],uRetPath))
    except Exception as e:
        Logger.error('GetPath for Android failed:'+str(e))

def GetDownloadFolder() -> cPath:
    return dPlaces.get('$lvar(1200)',cPath(''))

def GetDocumentsFolder() -> cPath:
    return dPlaces.get('$lvar(1202)',cPath(''))

def GetPicturesFolder() -> cPath:
    return dPlaces.get('$lvar(1203)',cPath(''))

def GetVideosFolder() -> cPath:
    return dPlaces.get('$lvar(1204)',cPath(''))

def GetMusicFolder() -> cPath:
    return dPlaces.get('$lvar(1205)',cPath(''))

def GetPlaces() -> List[Tuple[str,cPath]]:
    """
    Returns the list of available user places for the operating system
    """

    oPath:cPath
    aLocPlaces:List[Tuple[str,cPath]] = []
    uPlace:str

    oPath=GetDownloadFolder()
    if not oPath.IsEmpty():
        aLocPlaces.append((ReplaceVars('$lvar(1200)'),oPath))

    oPath=GetDocumentsFolder()
    if not oPath.IsEmpty():
        aLocPlaces.append((ReplaceVars('$lvar(1202)'),oPath))

    oPath=GetPicturesFolder()
    if not oPath.IsEmpty():
        aLocPlaces.append((ReplaceVars('$lvar(1203)'),oPath))

    oPath=GetVideosFolder()
    if not oPath.IsEmpty():
        aLocPlaces.append((ReplaceVars('$lvar(1204)'),oPath))

    oPath=GetMusicFolder()
    if not oPath.IsEmpty():
        aLocPlaces.append((ReplaceVars('$lvar(1205)'),oPath))

    return aLocPlaces

GetAllKnownFolders()