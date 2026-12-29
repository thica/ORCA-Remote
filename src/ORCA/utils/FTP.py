# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import List
from typing import Union
from typing import BinaryIO
import ftplib

from kivy.logger            import Logger

from ORCA.ui.ShowErrorPopUp import ShowErrorPopUp
from ORCA.utils.LogError    import LogError
from ORCA.utils.FileName    import cFileName
from ORCA.utils.Path        import cPath
from ORCA.utils.Wildcard    import MatchWildCard


__all__ = ['cFTP']

class cFTP:
    """ This for uploading files per FTP to an FTP server, NOT for downloading """

    PATH_CACHE: List = []

    def __init__(self, bEncrypt:bool = False):
        super().__init__()
        self.oFTP:Union[ftplib.FTP,None] = None
        self.bEncrypt:bool               = bEncrypt

    def DirExists(self,*, oPath: cPath) ->bool:
        """
        checks, if a remote ftp path exists

        :param cPath oPath: The remote path, to check
        :return: True/False
        """
        bExists:bool = False
        uPath:str    = oPath.unixstring

        if uPath not in self.PATH_CACHE:
            try:
                self.oFTP.cwd(uPath)
                bExists = True
                self.PATH_CACHE.append(uPath)
            except ftplib.error_perm as e:
                if str(e.args).count('550'):
                    bExists = False
        else:
            bExists = True
        return bExists

    def CreateDir(self,*, oPath:cPath, uSep:str='/') ->bool:
        """
        creates a remote ftp path
        :param cPath oPath: The Remote Path to create
        :param string uSep: The Separator to slit the pathes into it's sub pathes
        :return: True/False
        """

        uPath:str             = oPath.unixstring
        aSplitPath:List[str]  = uPath.split(uSep)
        uNewDir:str           = ''

        for uServerDir in aSplitPath:
            if uServerDir:
                uNewDir += uSep + uServerDir
                if not self.DirExists(oPath=cPath(uNewDir)):
                    try:
                        Logger.debug(f'Attempting to create directory ({uNewDir}) ...')
                        self.oFTP.mkd(uNewDir)
                    except Exception as e:
                        LogError(uMsg=f'can\'t create directory ({uNewDir}) ...', oException=e)
                        return False
        return True

    def ChangeDir(self,*,oPath:cPath)->bool:
        """
        Changes to a remote ftp directory

        :param cPath oPath: the remote path to create
        :return: True/False
        """
        try:
            self.oFTP.cwd(oPath.unixstring)
            return True
        except Exception as e:
            LogError(uMsg=f'can\'t change directory ({oPath.unixstring}) ...', oException=e)
        return False

    def Connect(self, *,uServer:str,uUserName:str='',uPassword:str='') ->bool:
        """ connects to an ftp server """
        if not self.bEncrypt: # Use standard FTP
            self.oFTP = ftplib.FTP(host=uServer)
        else: # Use sftp
            self.oFTP = ftplib.FTP_TLS(host=uServer)
        try:
            if self.Login(uUserName=uUserName,uPassword=uPassword) and self.bEncrypt:
                self.oFTP.prot_p()
            return True
        except Exception as e:
             ShowErrorPopUp(uMessage=LogError(uMsg=f'FTP: Could not connect to ({uServer})', oException=e))
        return False
    def DisConnect(self) ->bool:
        try:
            self.oFTP.quit()
        except Exception as e:
            LogError(uMsg='FTP: Could not disconnect', oException=e)
            return False
        return True
    def Login(self,*,uUserName:str, uPassword:str) ->bool:
        """ logs to an ftp server """
        try:
            self.oFTP.login(user=uUserName,passwd=uPassword)
            Logger.debug('Logged in as (%s)' % uUserName)
            return True
        except ftplib.error_perm as e:
            uMsg=LogError(uMsg='FTP: can\'t login, check Username/Password',oException=e)
        except Exception as e:
            uMsg=LogError(uMsg='FTP: can\'t login, general failure',oException=e)
        ShowErrorPopUp(uMessage=uMsg)
        return False

    def DirList(self,oRemotePath:cPath)-> List[cFileName]:
        """
        Get a Directory List from a ftp server

        :param cPath oRemotePath
        :return:
        """
        aRet:List[cFileName]=[]
        Logger.debug(f'Getting Filelist via FTP from {oRemotePath.unixstring}')
        try:
            aTmp=self.oFTP.nlst(oRemotePath.unixstring)
            for uSingleFileName in aTmp:
                aRet.append(cFileName(uSingleFileName))
        except Exception as e:
            LogError(uMsg=f'FTP: can\'t get directory lsisting ({oRemotePath.unixstring}), general failure', oException=e)
        return aRet


    def _UploadFile(self,*,oFile:cFileName,oRemoteSubPath:cPath) ->bool:
        """
        uploads a file to a ftp server

        :param cFileName oFile:
        :param cPath oRemoteSubPath:
        :return:
        """
        oFileHandle:BinaryIO = open(str(oFile),'rb')
        uFileName:str        = oFile.basename

        uDisplayFilename:str = uFileName

        Logger.debug(f'Sending {uDisplayFilename} via FTP to {oRemoteSubPath.unixstring}')
        uSendCmd:str = f'STOR {uFileName}'
        try:
            self.oFTP.storbinary(uSendCmd, oFileHandle)
            Logger.debug('FTP: Upload done!')
            oFileHandle.close()
            return True
        except Exception as e:
            LogError(uMsg=f'FTP: can\'t upload file ({uFileName}), general failure', oException=e)
            oFileHandle.close()
        return False


    def UploadLocalFile(self,*,oFile:cFileName, oBaseLocalDir:cPath, oBaseRemoteDir:cPath) ->bool:
        """
        Subfunction to upload a local file including sub pathes to a remote folder

        :param cFileName oFile: FileName to Upload
        :param cPath oBaseLocalDir: Local Path
        :param cPath oBaseRemoteDir: Remote FTP Path
        :return:
        """
        try:
            bRet:bool             = False
            uPath:str             = str(oFile.oPath)
            oRemoteSubPath:cPath  = cPath(uPath.replace(str(oBaseLocalDir), ''))
            oRemotePath:cPath     = cPath(uPath.replace(str(oBaseLocalDir), str(oBaseRemoteDir)))

            if not self.DirExists(oPath=oRemotePath):
                self.CreateDir(oPath=oRemotePath)

            if self.ChangeDir(oPath=oRemotePath):
                if oFile.Exists():
                    bRet = self._UploadFile(oFile=oFile,oRemoteSubPath=oRemoteSubPath)
                else:
                    Logger.warning (f'File no longer exists, ({oFile})!')

            return bRet

        except Exception as e:
            LogError(uMsg='Fatal FTP error',oException=e)
            return False

    def _DownloadFile(self,*,oFnLocalFile:cFileName,oPathRemote:cPath) ->bool:
        """
        downloads a file from a ftp server

        :param cFileName oFnLocalFile: Local filename to download to, basename will be taken as the ftp filename
        :param cPath oPathRemote: The remote FTP Path
        :return:
        """
        uFileName:str        = oFnLocalFile.basename
        uDisplayFilename:str = uFileName

        Logger.debug(f'Download ({uDisplayFilename}) via FTP from {oPathRemote.unixstring}')
        uGetCmd:str = 'RETR %s' % uFileName
        try:
            if self.ChangeDir(oPath=oPathRemote):
                oStream:BinaryIO = open(str(oFnLocalFile), 'wb')
                self.oFTP.retrbinary(uGetCmd, oStream.write)
                oStream.close()
                Logger.debug('FTP: Download done!')
            return True
        except Exception as e:
            LogError(uMsg=f'FTP: can\'t Download file ({uFileName}), general failure', oException=e)
        return False


    def DownloadRemoteFile(self,*,oFnFile:cFileName, oPathLocal:cPath, oPathRemote:cPath) ->bool:
        """
        Subfunction to download a remote file to a local folder

        :param cFileName oFnFile: FileName to Download
        :param cPath oPathLocal: Local Path
        :param cPath oPathRemote: Remote FTP Path
        :return:
        """
        try:
            bRet:bool
            uFnFile:str           = oFnFile.basename
            oFnLocal:cFileName    = cFileName(oPathLocal) + uFnFile

            if not oPathLocal.Exists():
                oPathLocal.Create()

            bRet = self._DownloadFile(oFnLocalFile=oFnLocal,oPathRemote=oPathRemote)

            return bRet

        except Exception as e:
            LogError(uMsg='Fatal FTP error',oException=e)
            return False


    def _DeleteFile(self,*,oFile:cFileName,oRemotePath:cPath) ->bool:
        """
        delete a file from a ftp server

        :param cFileName oFile:
        :param cPath oRemotePath:
        :return:
        """
        uFileName:str        = oFile.basename
        uDisplayFilename:str = uFileName

        # Logger.debug(f'Delete {uDisplayFilename} via FTP from {oRemotePath.unixstring}')
        uDeleteFileName:str = f'{oRemotePath.unixstring}/{uFileName}'

        try:
            self.oFTP.delete(uDeleteFileName)
            Logger.debug(f'FTP: Delete of {uDeleteFileName} done!')
            return True
        except Exception as e:
            LogError(uMsg=f'FTP: can\'t delete file ({uDeleteFileName}), general failure', oException=e)
        return False

    def DeleteRemoteFile(self,*,oFile:cFileName, oRemotePath:cPath) ->bool:
        """
        Subfunction to delete a file from a FTP Server

        :param cFileName oFile: FileName to delete
        :param cPath oRemotePath: Remote FTP Path
        :return:
        """
        try:
            bRet:bool             = False

            aFiles: List[cFileName] = self.DirList(oRemotePath)

            if self.ChangeDir(oPath=oRemotePath):
                for oRemoteFile in aFiles:
                    if MatchWildCard(uValue=oRemoteFile.basename,uMatchWithWildCard=oFile.basename):
                        bRet=self._DeleteFile(oFile=oRemoteFile,oRemotePath=oRemotePath)
            return bRet
        except Exception as e:
            LogError(uMsg='Fatal FTP error on delete file',oException=e)
            return False

