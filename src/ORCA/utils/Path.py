# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__             import annotations
from typing                 import List
from typing                 import Union
from typing                 import Callable
import os
import logging

from kivy.logger            import Logger

from os                     import listdir
from os                     import remove
from os                     import makedirs
from os                     import rename
from os.path                import isdir
from os.path                import join
from os.path                import exists
from shutil                 import rmtree
from copy import copy
from ORCA.utils.typeconvert import ToUnicode
from ORCA.utils.Filesystem  import AdjustPathToOs
from ORCA.utils.LogError    import LogError
from ORCA.vars.Replace      import ReplaceVars
from ORCA.utils.Wildcard    import MatchWildCard

uSeparator = os.sep

__all__ = ["CleanUp", "cPath","AdjustPathToUnix"]

def CleanUp(*,uFinal:str) -> str:
    while '//' in uFinal:
        uFinal = uFinal.replace('//', '/')
    while '\\\\' in uFinal:
        uFinal = uFinal.replace('\\\\', '\\')

    return AdjustPathToOs(uPath=ReplaceVars(uFinal))

def AdjustPathToUnix(*,uPath:str) ->str:
    """
    Adjust a path to Unix specific syntax

    :param string uPath: Path to convert to Unix syntax
    :return: Adjusted Path
    """

    if uPath:
        return uPath.replace('\\','/')
    return uPath


class cPath:
    def __init__(self, vPath:Union[str,cPath]=''):
        """
        :param unicode|cPath vPath:
        """
        self.uRaw:str = ''
        if isinstance(vPath, str):
            self.uRaw        = vPath
        elif isinstance(vPath, cPath):
            self.uRaw = vPath.uRaw
        # self.uFinal:str      = ''
        # self.bDirty:bool     = True

        if Logger.level==logging.DEBUG:
            if '.' in self.uRaw[-4:]:
                LogError(uMsg='do not pass full filenames to a path | '+self.uRaw, bTrackStack=True)

        self.Normalize()

    def __add__(self, uPath:Union[str, cPath]) -> cPath:
        oRet:cPath = copy(self)
        if isinstance(uPath, str):
            oRet.uRaw       += uPath
        elif isinstance(uPath, cPath):
            oRet.uRaw += uPath.uRaw
        else:
            oRet.uRaw += str(uPath)

        oRet.Normalize()
        return oRet

    def __radd__(self, uOther:str) -> str:
        if isinstance(uOther, str):
            return uOther+str(self)
        else:
            LogError(uMsg=f'You can only add strings to a path: {str(uOther)}' ,bTrackStack=True)
            return uOther

    def Normalize(self)->None:
        if self.uRaw and not self.uRaw.endswith('/'):
            # self.uRaw+=uSeparator
            self.uRaw += '/'

    def ImportFullPath(self,*,uFnFullName:str) -> cPath:
        self.uRaw=os.path.dirname(uFnFullName)
        self.Normalize()
        return self

    @property
    def string(self) -> str:
        return CleanUp(uFinal=self.uRaw)

    @property
    def unixstring(self) -> str:
        return AdjustPathToUnix(uPath=CleanUp(uFinal=self.uRaw))


    def __str__(self) -> str:
        return CleanUp(uFinal=self.uRaw)

    def Create(self) -> bool:
        """
        Creates a folder (including missing parent folders)

        :return: True, if the folder exists afterwards (regardless of whether it existed before)
        """

        uPath: str = str(self)
        uReason: str = 'unknown reason'

        try:
            makedirs(uPath, exist_ok=True)
        except OSError as e:
            uReason = str(e)

        if self.Exists():
            Logger.debug(f'Created folder "{uPath}"')
            return True

        Logger.warning(f'Could not create folder: {uPath}  reason: {uReason}')
        return False

    def _MakeEntry(self, *, uRootDir: str, uItem: str, bFullPath: bool, uFilter: str) -> Union[str, None]:
        """
        Applies the filter to a single entry and returns the entry in the requested form,
        or None if the entry does not match the filter
        """
        if uFilter and not MatchWildCard(uValue=uItem, uMatchWithWildCard=uFilter):
            return None
        if bFullPath:
            return AdjustPathToOs(uPath=f'{uRootDir}/{uItem}')
        return uItem

    def GetFolderList(self, *, bFullPath: bool = False, uFilter: str = '') -> List[str]:
        """
        Returns a list of all folders in a path

        :param bool bFullPath: If True, the folder entries include the full folder structure, otherwise only the folder name is returned
        :param str uFilter: If given, return only folders where the filter matches the folder name. Can contain wildcards
        :return: A list of all folders in a folder
        """

        aFolders: List[str] = []
        uRootDir: str = ''
        try:
            uRootDir = CleanUp(uFinal=str(self))
            for uItem in listdir(uRootDir):
                if isdir(join(uRootDir, uItem)):
                    uEntry: Union[str, None] = self._MakeEntry(uRootDir=uRootDir, uItem=uItem, bFullPath=bFullPath, uFilter=uFilter)
                    if uEntry is not None:
                        aFolders.append(uEntry)
        except Exception as e:
            Logger.warning(f'can\'t get Dirlist {ToUnicode(e)} {uRootDir}')
        return aFolders

    def GetFileList(self, *, bSubDirs: bool = False, bFullPath: bool = False, uFilter: str = '') -> List[str]:
        """
        Returns a list of all files in a folder

        :param bool bSubDirs: If True, includes files in sub folders
        :param bool bFullPath: If True, the file entries include the full folder structure, otherwise only the file name is returned
        :param str uFilter: If given, return only files where the filter matches the file name. Can contain wildcards
        :return: A list of all files
        """

        aFiles: List[str] = []
        uRootDir: str = str(self)
        try:
            for uItem in listdir(uRootDir):
                if isdir(join(uRootDir, uItem)):
                    if bSubDirs:
                        aFiles.extend((cPath(uRootDir) + uItem).GetFileList(bSubDirs=bSubDirs, bFullPath=bFullPath, uFilter=uFilter))
                else:
                    uEntry: Union[str, None] = self._MakeEntry(uRootDir=uRootDir, uItem=uItem, bFullPath=bFullPath, uFilter=uFilter)
                    if uEntry is not None:
                        aFiles.append(uEntry)
        except Exception as e:
            Logger.debug(f'can\'t get File list: {ToUnicode(str(e))} : {uRootDir}')
        return aFiles

    def Exists(self) -> bool:
        """
        Checks if a Path / Directory exists
        Not complete clean, but sufficient for purpose

        :return: Returns True if the given path name exists
        """
        return exists(str(self))

    def Delete(self, bSilent:bool=False) -> bool:
        """
        Deletes a folder (Needs to be inside the Orca folder structure)
        :param bool bSilent: If set, no warning is displayed
        :return: True, if successful
        """

        uPath:str = str(self)

        if uPath=='':
            return False
        if uPath=='/':
            return False
        if uPath=='\\':
            return False
        if uPath.startswith('.'):
            return False

        try:
            rmtree(uPath,False)
            return True
        except Exception as e:
            if not bSilent:
                Logger.warning (msg=f'can\'t remove folder [{uPath}]: {ToUnicode(e)}  ')
            return False

    def Copy(self,*,oDest:cPath, fIgnoreFiles:Union[Callable,None]=None) -> bool:
        """
        Copys a folder

        :param oDest: target folder name
        :param fIgnoreFiles: Function to check, if files should be copied
        :return: True, if successful
        """

        from ORCA.utils.FileName import cFileName
        aFiles:List
        aIgnored:set
        aFolders:List
        oFolder:cPath

        try:

            aFiles = self.GetFileList(bSubDirs=False,bFullPath=False)
            if fIgnoreFiles is not None:
                aIgnored = fIgnoreFiles(str(self), aFiles)
            else:
                aIgnored = set()

            if str(self) in aIgnored:
                return True

            aFolders = self.GetFolderList(bFullPath=False)

            oDest.Create()
            for uFolder in aFolders:
                oFolder=cPath(oDest)+uFolder
                (self+uFolder).Copy(oDest=oFolder,fIgnoreFiles=fIgnoreFiles)

            for uFile in aFiles:
                if not uFile in aIgnored:
                    (cFileName(self)+uFile).Copy(oNewFile=cFileName(oDest)+uFile)

            return True
        except Exception as e:
            LogError (uMsg=f'can\'t copy folder [{self}] to [{oDest}]', oException=e)
            return False

    def GetBaseFolder(self) -> str:
        """
        Returns the name of the last/base folder

        :return: the base folder name (eg: GetBaseFolder('c:/foo/bar') returns bar)
        """

        uTmp:str = str(self)
        uRet:str
        if "/" in uTmp:
            uRet = uTmp[uTmp.rfind('/',0,-1)+1:]
        else:
            uRet = uTmp[uTmp.rfind('\\',0,-1)+1:]
        return uRet


    def GetParentFolder(self,*, bFullPath:bool=True) -> cPath:
        """
        Returns the parent folder name,

        :param bool bFullPath: True/False to return the full path or just the folder name
        :return: the parent folder name (eg: GetParentFolder('c:/foo/bar',True) returns c:/foo as a cPath object)
        """

        uTmp:str            = str(self)
        uBaseFolder:str     = self.GetBaseFolder()
        uParentFolder:str   = uTmp[0:-len(uBaseFolder)-1]

        if bFullPath:
            return cPath(uParentFolder)
        else:
            return cPath(uParentFolder).GetBaseFolder()

    @classmethod
    def CheckIsDir(cls,*,uCheckName:str) -> bool:
        """
        Checks, if a reference is a folder

        :param uCheckName: reference to check, if Folder
        :return: Returns True if the the given path name exists
        """

        try:
            return isdir(uCheckName)
        except Exception:
            return False


    def IsDir(self) -> bool:
        """
        Checks, if a reference is a folder

        :rtype: bool
        :return: Returns True if the the given path name exists
        """

        try:
            return isdir(str(self))
        except Exception:
            return False

    def Clear(self) -> bool:
        """
        Clear() just removes the files within a folder
        It is not deleting the folder itself, and is not handling sub folders

        :return: True, if successful
        """
        aFiles:List[str]
        uFile:str
        try:
            aFiles=self.GetFileList(bSubDirs=False, bFullPath=True)
            for uFile in aFiles:
                remove(uFile)
            return True
        except Exception:
            return False

    def IsWriteable(self) -> bool:
        """
        Checks, if we have write access to a folder
        Writes, reads and removes a uniquely named temporary file, nothing is left behind
        A missing folder is created first
        :return: True, if the directory has write access
        """
        import tempfile
        iHandle:int   = -1
        uTestFile:str = ''
        try:
            if not self.Exists():
                self.Create()
            iHandle, uTestFile = tempfile.mkstemp(prefix='.orcatest_', dir=str(self))
            os.write(iHandle, b'ORCA')
            os.lseek(iHandle, 0, os.SEEK_SET)
            return os.read(iHandle, 4) == b'ORCA'
        except Exception as e:
            Logger.debug(f'IsWriteable: No write access to {self}: {e}')
            return False
        finally:
            if iHandle != -1:
                try:
                    os.close(iHandle)
                except OSError:
                    pass
            if uTestFile:
                try:
                    os.remove(uTestFile)
                except OSError as e:
                    Logger.warning(f'IsWriteable: Can\'t remove test file {uTestFile}: {e}')

    def Rename(self,*,oNewPath:cPath) -> bool:
        """
        Renames a folder

        :param cPath oNewPath: New Folder name
        :return: True, if successful
        """

        try:
            if self.Exists():
                if not oNewPath.Exists():
                    rename(str(self),str(oNewPath))
                    return True
            return False
        except Exception as e:
            LogError (uMsg=f'can\'t rename folder [{self}] to [{oNewPath}]', oException=e)
            return False

    def IsEmpty(self) -> bool:
        """
        Returns, if the Path object is empty
        """
        return self.uRaw==''
