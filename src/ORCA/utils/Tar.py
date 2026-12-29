# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                             import Callable
from typing                             import List
from typing                             import Optional

from fnmatch                            import fnmatch
from os                                 import walk
from os.path                            import dirname
from os.path                            import isabs
from os.path                            import join
from time                               import time
import tarfile

from kivy.logger                        import Logger
from kivy.clock                         import Clock

from ORCA.ui.ProgressBar                import cProgressBar
from ORCA.utils.FileName                import cFileName
from ORCA.utils.Filesystem              import IsArchiveNameSafe
from ORCA.utils.Filesystem              import IsInsideFolder
from ORCA.utils.LogError                import LogError
from ORCA.utils.Path                    import cPath
from ORCA.utils.ScreenUpdateWorker      import ScreenUpdateWorker
from ORCA.utils.typeconvert             import ToUnicode
from ORCA.vars.Access                   import SetVar
from ORCA.vars.Replace                  import ReplaceVars

__all__ = ['cTarFile','cTarPath']

def GetWriteMode(*,oFnTarDest:cFileName, uDefaultMode:str='') -> str:
    uMode:str
    if oFnTarDest.Exists():
        uMode = 'w'
    else:
        uMode = 'x'

    if uDefaultMode:
        uMode+=':'+uDefaultMode
    else:
        uMode+=':'+oFnTarDest.Extension()[1:]

    return uMode

def IsTarMemberSafe(*,oMember:tarfile.TarInfo, oPath:cPath) -> bool:
    """
    Checks, if a member of a tar file stays within the target folder (name and link target)
    Used only, if the python version does not provide the tarfile data filter

    :param oMember: The tar member
    :param oPath: The target folder
    :return: True, if the member is safe to unpack
    """

    uPath:str = str(oPath)
    uTarget:str
    if not IsArchiveNameSafe(uName=oMember.name):
        return False
    if not IsInsideFolder(uFolder=uPath, uFile=join(uPath, oMember.name)):
        return False
    if oMember.issym() or oMember.islnk():
        # absolute link targets are not allowed ('..' is allowed in links, the resolved target is checked below)
        if isabs(oMember.linkname) or oMember.linkname.replace('\\', '/').startswith('/'):
            return False
        if oMember.issym():
            # symbolic links are relative to the folder of the link
            uTarget = join(uPath, dirname(oMember.name), oMember.linkname)
        else:
            # hard links are relative to the archive root
            uTarget = join(uPath, oMember.linkname)
        if not IsInsideFolder(uFolder=uPath, uFile=uTarget):
            return False
    if oMember.isdev():
        return False
    return True

def ExtractTarMember(*,oTarFile:tarfile.TarFile, oMember:tarfile.TarInfo, oPath:cPath) -> None:
    """
    Extracts a single member of a tar file: never writes outside of the target folder
    Uses the data filter of the tarfile module (python >= 3.12, default in 3.14), otherwise an own check

    :param oTarFile: The opened tar file
    :param oMember: The member to extract
    :param oPath: The target folder
    """

    if hasattr(tarfile, 'data_filter'):
        try:
            oTarFile.extract(oMember, path=str(oPath), filter='data')
        except tarfile.FilterError as e:
            Logger.warning(f'Untar: Skipping file outside of the target folder: [{oMember.name}]: {e}')
        return

    if IsTarMemberSafe(oMember=oMember, oPath=oPath):
        oTarFile.extract(oMember, path=str(oPath))
    else:
        Logger.warning(f'Untar: Skipping file outside of the target folder: [{oMember.name}]')

class cTarFile(cFileName):
    def IsTarFile(self)-> bool:
        """
        Checks if a file is a tarfile
        :return: True  is file is a tarfile
        """

        try:
            return tarfile.is_tarfile(str(self))
        except Exception as e:
            LogError(uMsg=f'IstarFile: Error for: {self}', oException=e)
            return False

    def TarFile(self,*, oTarDest:cFileName, uRemovePath:str='', uCompressionMode:str = '') -> bool:
        """
        tars a single file to a tar file

        :param oTarDest: Destination tar file
        :param uRemovePath: Removes a specific folder part from the tar file
        :param uCompressionMode: Sets Compression Mode: If not given, it will be taken from the file extension
        :return: True is successful
        """

        uMode:str
        try:
            uMode = GetWriteMode(oFnTarDest=oTarDest,uDefaultMode=uCompressionMode)
            with tarfile.open(name=str(oTarDest), mode=uMode) as oTarFile:
                if uRemovePath == '':
                    oTarFile.add(name=str(self))
                else:
                    uArc:str = str(self)[len(uRemovePath):]
                    oTarFile.add(name=str(self), arcname=uArc)
            return True
        except Exception as e:
            Logger.critical('Tar: Fatal Error Taring File:' + ToUnicode(e))
            # do not leave an incomplete tar file
            oTarDest.Delete()
            return False

    def UnTar(self, oPath:cPath, bDeleteTargetFolder:bool=False, bDeleteSourceAfter:bool=False, oProgressBar: Optional[cProgressBar]=None,uVarFlagName:str='') -> bool:

        """
        Untar a tar file  to a path
        If the output location does not yet exist, it creates it


        :param oPath: The destination path
        :param bDeleteTargetFolder: If True, the Target folder will be deleted befor extraction the archive
        :param bDeleteSourceAfter: If True, the tarfile will be deleted after the extraction
        :param oProgressBar: If given, the untur uses the progressbar: Attention: In this case a thread will be opened and the function returns with true immidiatly
        :param uVarFlagName: For progressbar only: The Name of the variable to be set with "finished" after the archivive has been extracted
        :return:
        """


        if oProgressBar is not None:
            ScreenUpdateWorker(pFunction=self.UnTarWithProgressBar_Sub, oPath=oPath, oProgressBar=oProgressBar, bDeleteTargetFolder=bDeleteTargetFolder, bDeleteSourceAfter=bDeleteSourceAfter, uVarFlagName=uVarFlagName)
            return True

        try:
            if bDeleteTargetFolder:
                Logger.debug(f'Delete Target Folder:  [{oPath}]')
                oPath.Delete()

            Logger.debug(f'Extracting file [{self}] to path [{oPath}]')
            with tarfile.open(str(self), 'r') as oTarFile:
                for oMember in oTarFile.getmembers():
                    ExtractTarMember(oTarFile=oTarFile, oMember=oMember, oPath=oPath)
            if bDeleteSourceAfter:
                self.Delete()
            return True
        except Exception as e:
            LogError(uMsg='Untar: Fatal Error untaring file',oException=e)
            return False


    def UnTarWithProgressBar_Sub(self, oProgressBar: cProgressBar, uVarFlagName: str, pUpate_Screen: Callable, oPath: cPath,bDeleteTargetFolder:bool=False,bDeleteSourceAfter:bool=False) -> None:
        """
        This function does not wait until unpack is finshed
        If unpack is finished, the Var ist set to 'finished' instead
        """

        oTarFile: tarfile.TarFile
        aTarFiles: List
        iTotal: int
        iIndex: int
        fIntervall = 0.2  # 5-Updates per Scecond
        oNextCall = time() + fIntervall
        uCurrentMessage:str = "Untar"
        iCurrentIndex:int
        uCurrentMessage2:str

        try:
            if oProgressBar is not None:
                uCurrentMessage = oProgressBar.GetMessage()
                oProgressBar.SaveValues()

            if bDeleteTargetFolder:
                uCurrentMessage2=f'Delete Target Folder:  [{oPath}]'
                Logger.debug(uCurrentMessage2)
                if oProgressBar is not None:
                    oProgressBar.Update(0)
                    oProgressBar.Update(iCurrent=-1, uTxt=uCurrentMessage2)
                    if pUpate_Screen is not None:
                        Clock.schedule_once(pUpate_Screen, 0)
                oPath.Delete()

            uCurrentMessage2 = uCurrentMessage + ReplaceVars(' ($lvar(830))')

            if oProgressBar is not None:
                oProgressBar.Update(0)
                oProgressBar.Update(iCurrent=-1, uTxt=uCurrentMessage2)
                if pUpate_Screen is not None:
                    Clock.schedule_once(pUpate_Screen, 0)

            with tarfile.open(str(self), "r:*") as oTarFile:
                aTarFiles = oTarFile.getmembers()
                iTotal = len(aTarFiles)

                if oProgressBar is not None:
                    oProgressBar.SetMax(iTotal)
                    oProgressBar.Update(iCurrent=-1, uTxt=uCurrentMessage)
                    if pUpate_Screen is not None:
                        Clock.schedule_once(pUpate_Screen, 0)

                for iIndex, oFile in enumerate(aTarFiles, start=1):
                    oNow = time()
                    ExtractTarMember(oTarFile=oTarFile, oMember=oFile, oPath=oPath)
                    if oProgressBar is not None:
                        if oNow >= oNextCall:
                            oNextCall = time() + fIntervall
                            oProgressBar.Update(iCurrent=iIndex)
                            if pUpate_Screen is not None:
                                Clock.schedule_once(pUpate_Screen, 0)

            uCurrentMessage2 = uCurrentMessage + ReplaceVars(' ($lvar(6040))')
            if oProgressBar is not None:
                oProgressBar.Update(iCurrent=iTotal, uTxt=uCurrentMessage2)
                oProgressBar.RestoreValues()
                if pUpate_Screen is not None:
                    Clock.schedule_once(pUpate_Screen, 0)

            if bDeleteSourceAfter:
                self.Delete()

        except Exception as e:
            Logger.error(f"Error on Unpack Tar:{e}")
        SetVar(uVarName=uVarFlagName, oVarValue='finished')


class cTarPath(cPath):
    def TarFolder(self, oFnTarDest:cFileName, uRemovePath:str='', aSkipFiles:Optional[List[str]]=None, uCompressionMode:str = '')-> bool:
        """
        Tars a folder to a tar file

        :param oFnTarDest: Destination tar file
        :param uRemovePath: Removes a specific folder part from the tar files
        :param aSkipFiles: List of files to exclude from the tar files
        :param uCompressionMode: Sets Compression Mode: If not given, it will be taken from the file extension
        :return: True is successful
        """

        uRoot:str
        uMode:str

        if aSkipFiles is None:
            aSkipFiles = []

        try:
            Logger.debug(f'Taring path [{self}] to file [{oFnTarDest}] , removing path [{uRemovePath}]')
            uMode = GetWriteMode(oFnTarDest=oFnTarDest,uDefaultMode=uCompressionMode)
            with tarfile.open(name=str(oFnTarDest), mode=uMode) as oTarFile:
                for uRoot, uDirs, uFiles in walk(str(self)):
                    for uFile in uFiles:
                        uFile      = join(uRoot, uFile)
                        uFile2:str = ''
                        if uRemovePath != '':
                            uFile2 = uFile[len(uRemovePath) + 1:]

                        bSkip:bool = False
                        if (uFile in aSkipFiles) or (uFile2 in aSkipFiles):
                            bSkip = True
                        for uSkipFile in aSkipFiles:
                            if uSkipFile.endswith('*'):
                                uSkipFile = uSkipFile[:-1]
                                if uFile.startswith(uSkipFile):
                                    bSkip = True
                                    break
                            if uSkipFile.startswith('*'):
                                if uFile.endswith(uSkipFile[1:]):
                                    bSkip = True
                                    break
                            if not bSkip:
                                if fnmatch(uFile, uSkipFile):
                                    bSkip = True
                                    break

                        if not bSkip:
                            if uRemovePath == '':
                                oTarFile.add(name=uFile)
                            else:
                                uArc:str = uFile[len(uRemovePath):]
                                oTarFile.add(name=uFile, arcname=uArc)
                        else:
                            Logger.debug(f'Skip Taring File [{uFile}]')

            return True
        except Exception as e:
            uMsg = 'Tar: Fatal Error taring Directory:' + ToUnicode(e)
            Logger.critical(uMsg)
            # do not leave an incomplete tar file
            oFnTarDest.Delete()
            return False

