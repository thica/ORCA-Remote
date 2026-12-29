# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from typing import List
from typing import Optional
from typing import Tuple
import os
import re
import string
from urllib.parse import quote

import requests

from kivy.logger            import Logger

from ORCA.ui.ShowErrorPopUp import ShowErrorPopUp
from ORCA.utils.LogError    import LogError
from ORCA.utils.FileName    import cFileName
from ORCA.utils.Path        import cPath
from ORCA.utils.Wildcard    import MatchWildCard


__all__ = ['cGithub']

class cGithub:
    """
    Emulates the interface of cFTP on top of GitHub Releases.

    GitHub Releases know neither folders nor sub folders, so the folder structure is emulated:

    - The first (top most) folder of a remote path is the release.
      The release tag is  <uReleasePrefix> + <encoded folder name>  (default prefix: 'Repository_').
      A missing release is created automatically.
    - The remaining sub folders and the file name are flattened into the name of one release asset.
      The name is reversible encoded (see EncodeName / DecodeName), so on download the original
      file name and path are restored.
    - Sub folders are virtual: they exist as soon as an asset below them exists.

    The encoding uses only ASCII letters and digits, and does NOT use '-' or '_' as
    escape or separator characters, as they may be part of the original file names.

    Rate limit handling:
    Without an access token, GitHub allows only about 60 REST API requests per hour and IP address.
    Therefore downloads without a token (public repositories) do not use the REST API at all,
    but the public release download URL, which does not count against this limit.
    """

    API_URL:str                 = 'https://api.github.com'
    UPLOAD_URL:str              = 'https://uploads.github.com'
    DOWNLOAD_URL:str           = 'https://github.com'
    API_VERSION:str             = '2022-11-28'
    TIMEOUT:int                 = 30        # seconds, for API calls
    TRANSFER_TIMEOUT:int        = 600       # seconds, for up- and downloads
    CHUNK_SIZE:int              = 65536
    MAX_ASSET_NAME_LENGTH:int   = 255

    # Escape character of the name encoding. Every original occurrence of it is escaped as well.
    ESCAPE_CHAR:str             = 'Q'
    # Characters, which are kept as they are (the escape char and some dots are handled separately)
    SAFE_CHARS:str              = string.ascii_letters + string.digits + '.-_'
    REGEX_ESCAPED               = re.compile(ESCAPE_CHAR + '[0-9A-F]{2}')
    REGEX_ESCAPED_SEQUENCE      = re.compile('(?:' + ESCAPE_CHAR + '[0-9A-F]{2})+')

    def __init__(self, uReleasePrefix:str = 'Repository_'):
        super().__init__()
        self.uReleasePrefix:str                 = uReleasePrefix
        self.uRepository:str                    = ''            # 'owner/repository'
        self.oSession:Optional[requests.Session]= None
        self.bCanWrite:bool                     = False
        self.bHasToken:bool                     = False         # True, if an access token is used
        self.dReleaseIds:Dict[str,int]          = {}            # cache: release tag -> release id
        self.dAssetCache:Dict[int,List[Dict]]   = {}            # cache: release id -> list of assets
        self.aCreatedDirs:List[str]             = []            # virtual (empty) folders created in this session
        self.bConnected: bool                   = False
        self.uToken: str                        = ''
    # ------------------------------------------------------------------
    # Name encoding
    # ------------------------------------------------------------------

    @classmethod
    def EncodeName(cls, uName:str) -> str:
        """
        Encodes an arbitrary (relative) path or file name into a string, which GitHub accepts unchanged
        as release tag or asset name. Allowed characters are letters, digits, '.', '-', '_'.
        Every other character (including '/') is replaced by ESCAPE_CHAR + two hex digits per UTF-8 byte.
        The escape char itself is escaped, too, so the encoding is always reversible.
        A dot is escaped, if it is the first or last character or follows another dot
        (GitHub strips leading dots, and git refs do not allow '..').

        :param str uName: The name to encode
        :return: The encoded name
        """
        aRet:List[str]  = []
        iLast:int       = len(uName) - 1

        for iIndex, uChar in enumerate(uName):
            bKeep:bool = uChar in cls.SAFE_CHARS and uChar != cls.ESCAPE_CHAR
            if bKeep and uChar == '.':
                if iIndex == 0 or iIndex == iLast or uName[iIndex-1] == '.':
                    bKeep = False
            if bKeep:
                aRet.append(uChar)
            else:
                for iByte in uChar.encode('utf-8'):
                    aRet.append(f'{cls.ESCAPE_CHAR}{iByte:02X}')
        return ''.join(aRet)

    @classmethod
    def DecodeName(cls, uName:str) -> str:
        """
        Reverts EncodeName

        :param str uName: The encoded name
        :return: The original name
        """
        return cls.REGEX_ESCAPED_SEQUENCE.sub(cls._DecodeMatch, uName)

    @classmethod
    def _DecodeMatch(cls, oMatch) -> str:
        """ Decodes one sequence of escaped bytes (e.g. 'Q2FQ41') """
        return bytes.fromhex(oMatch.group(0).replace(cls.ESCAPE_CHAR,'')).decode('utf-8',errors='replace')

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _SplitPath(oPath:cPath) -> Tuple[str,str]:
        """
        Splits a remote path into the release name (top most folder) and the sub path below

        :param cPath oPath: The remote path
        :return: Tuple (release name, sub path), both can be empty
        """
        aParts:List[str] = [uPart for uPart in oPath.unixstring.split('/') if uPart]
        if not aParts:
            return '', ''
        return aParts[0], '/'.join(aParts[1:])

    @staticmethod
    def _SplitRelPath(uRelPath:str) -> Tuple[str,str]:
        """ Splits 'a/b/file.txt' into ('a/b', 'file.txt') """
        uDir, _, uFileName = uRelPath.rpartition('/')
        return uDir, uFileName

    def _GetTag(self, uRelease:str) -> str:
        """ Builds the release tag from the release name """
        return self.uReleasePrefix + self.EncodeName(uRelease)

    def _ToTag(self, uRelease:str) -> str:
        """ Builds the release tag from a release name, which is given with or without the release prefix """
        if not uRelease.startswith(self.uReleasePrefix):
            return self._GetTag(uRelease)
        return self.EncodeName(uRelease)

    def _LogResponseError(self, *, uMsg:str, oResponse:requests.Response) -> str:
        """ Logs a failed HTTP response and returns the error message """
        try:
            uDetail:str = str(oResponse.json().get('message',''))
        except Exception:
            uDetail = oResponse.text[:200]
        if oResponse.status_code in (403,429) and oResponse.headers.get('X-RateLimit-Remaining') == '0':
            uDetail += ' (GitHub API rate limit exceeded)'
        return LogError(uMsg=f'{uMsg}: HTTP {oResponse.status_code} {uDetail}', oException=None)

    def _Request(self, *, uMethod:str, uUrl:str, dHeaders:Optional[Dict[str,str]]=None, **kwargs) -> Optional[requests.Response]:
        """
        Executes a HTTP request using the session of this connection

        :return: The response, or None on network errors
        """
        if self.oSession is None:
            LogError(uMsg='GitHub: not connected', oException=None)
            return None
        kwargs.setdefault('timeout', self.TIMEOUT)
        try:
            return self.oSession.request(uMethod, uUrl, headers=dHeaders, **kwargs)
        except Exception as e:
            LogError(uMsg=f'GitHub: request failed ({uMethod} {uUrl})', oException=e)
        return None

    def _CheckWrite(self) -> bool:
        """ Checks, if the current login is allowed to write """
        if not self.bCanWrite:
            ShowErrorPopUp(uMessage=LogError(uMsg='GitHub: no write permission, check the access token', oException=None))
        return self.bCanWrite

    # ------------------------------------------------------------------
    # Releases and assets
    # ------------------------------------------------------------------

    def _GetRelease(self, uRelease:str, bCreate:bool=False) -> Optional[int]:
        """
        Gets the id of a release, optionally creates the release, if it does not exist

        :param str uRelease: The release name (top most folder)
        :param bool bCreate: If True, a missing release will be created
        :return: The release id or None
        """

        uTag:str = self._ToTag(uRelease)

        if uTag in self.dReleaseIds:
            return self.dReleaseIds[uTag]

        uUrl:str = f'{self.API_URL}/repos/{self.uRepository}/releases/tags/{quote(uTag,safe="")}'
        oResponse:Optional[requests.Response] = self._Request(uMethod='GET', uUrl=uUrl)
        if oResponse is None:
            return None
        if oResponse.status_code == 200:
            self.dReleaseIds[uTag] = oResponse.json()['id']
            return self.dReleaseIds[uTag]
        if oResponse.status_code != 404:
            self._LogResponseError(uMsg=f'GitHub: can\'t get release ({uTag})', oResponse=oResponse)
            return None
        if not bCreate or not self._CheckWrite():
            return None

        Logger.debug(f'Attempting to create release ({uTag}) ...')
        dBody: Dict = {'tag_name': uTag, 'name': uTag, 'body': 'Created by ORCA', 'draft': False, 'prerelease': False, 'make_latest': 'false'}
        oResponse = self._Request(uMethod='POST', uUrl=f'{self.API_URL}/repos/{self.uRepository}/releases', json=dBody)
        if oResponse is None:
            return None
        if oResponse.status_code == 201:
            self.dReleaseIds[uTag] = oResponse.json()['id']
            return self.dReleaseIds[uTag]
        if oResponse.status_code == 422:
            # maybe created by someone else in the meantime
            return self._GetRelease(uRelease, bCreate=False)
        self._LogResponseError(uMsg=f'GitHub: can\'t create release ({uTag})', oResponse=oResponse)
        return None

    def _ListAssets(self, iReleaseId:int, bRefresh:bool=False) -> Optional[List[Dict]]:
        """
        Lists all assets of a release (handles paging)

        :param int iReleaseId: The release id
        :param bool bRefresh: If True, the cache will be ignored
        :return: List of asset dicts or None on error
        """
        if not bRefresh and iReleaseId in self.dAssetCache:
            return self.dAssetCache[iReleaseId]

        aAssets:List[Dict]  = []
        iPage:int           = 1
        while True:
            uUrl:str = f'{self.API_URL}/repos/{self.uRepository}/releases/{iReleaseId}/assets'
            oResponse:Optional[requests.Response] = self._Request(uMethod='GET', uUrl=uUrl, params={'per_page':100, 'page':iPage})
            if oResponse is None:
                return None
            if oResponse.status_code != 200:
                self._LogResponseError(uMsg='GitHub: can\'t list assets', oResponse=oResponse)
                return None
            aPage:List[Dict] = oResponse.json()
            aAssets += aPage
            if len(aPage) < 100:
                break
            iPage += 1
        self.dAssetCache[iReleaseId] = aAssets
        return aAssets

    def _FindAsset(self, iReleaseId:int, uRelPath:str, bRefresh:bool=False) -> Optional[Dict]:
        """ Finds the asset, which belongs to a relative path (sub folders + file name) """
        aAssets:Optional[List[Dict]] = self._ListAssets(iReleaseId, bRefresh)
        if aAssets is None:
            return None
        uAssetName:str = self.EncodeName(uRelPath)
        for dAsset in aAssets:
            if dAsset.get('name') == uAssetName:
                return dAsset
        return None

    def _DeleteAsset(self, *, iReleaseId:int, dAsset:Dict) -> bool:
        """ Deletes a single asset """
        self.dAssetCache.pop(iReleaseId, None)
        oResponse:Optional[requests.Response] = self._Request(uMethod='DELETE', uUrl=f'{self.API_URL}/repos/{self.uRepository}/releases/assets/{dAsset["id"]}')
        if oResponse is None:
            return False
        if oResponse.status_code == 204:
            Logger.debug(f'GitHub: Delete of {dAsset.get("name")} done!')
            return True
        self._LogResponseError(uMsg=f'GitHub: can\'t delete file ({dAsset.get("name")})', oResponse=oResponse)
        return False

    # ------------------------------------------------------------------
    # Public interface, similar to cFTP
    # ------------------------------------------------------------------

    def DirExists(self,*, oPath: cPath) ->bool:
        """
        checks, if a remote path exists.
        The root always exists, a first level folder exists, if the release exists,
        a deeper folder exists, if there is a file below it (or it has been created in this session)

        :param cPath oPath: The remote path, to check
        :return: True/False
        """
        uRelease:str
        uSubPath:str
        uRelease, uSubPath = self._SplitPath(oPath)

        if not uRelease:
            return True
        iReleaseId:Optional[int] = self._GetRelease(uRelease)
        if iReleaseId is None:
            return False
        if not uSubPath:
            return True
        if f'{uRelease}/{uSubPath}' in self.aCreatedDirs:
            return True

        aAssets:Optional[List[Dict]] = self._ListAssets(iReleaseId)
        if aAssets is None:
            return False
        for dAsset in aAssets:
            if self.DecodeName(dAsset.get('name','')).startswith(uSubPath + '/'):
                return True
        return False

    def CreateDir(self,*, oPath:cPath, uSep:str='/') ->bool:
        """
        creates a remote path. The first level folder creates a release (if not existing),
        deeper folders are virtual and need no action

        :param cPath oPath: The Remote Path to create
        :param string uSep: Not used, only for compatibility with cFTP
        :return: True/False
        """
        uRelease:str
        uSubPath:str
        uRelease, uSubPath = self._SplitPath(oPath)

        if not uRelease:
            return True
        if self._GetRelease(uRelease, bCreate=True) is None:
            return False

        uDir:str = uRelease
        for uPart in [uPart for uPart in uSubPath.split('/') if uPart]:
            uDir += '/' + uPart
            if uDir not in self.aCreatedDirs:
                self.aCreatedDirs.append(uDir)
        return True

    def ChangeDir(self,*,oPath:cPath)->bool:
        """
        Only for compatibility with cFTP: there is no current directory, all functions take full remote paths.
        Returns, if the directory exists

        :param cPath oPath: the remote path
        :return: True/False
        """
        return self.DirExists(oPath=oPath)

    def Connect(self, *,uRepository:str, uToken:str='') ->bool:
        """
        connects to a GitHub repository

        :param str uRepository: The repository as 'owner/repository'
        :param str uToken: Access token. Optional for downloading from a public repository,
                           required for uploading, deleting and for private repositories
                           (fine grained token with 'Contents: Read and write')
        :return: True/False
        """

        if self.IsConnected(uRepository=uRepository, uToken=uToken):
            return True

        self.uRepository = uRepository.strip().strip('/')
        if self.uRepository.count('/') != 1:
            ShowErrorPopUp(uMessage=LogError(uMsg=f'GitHub: repository must be given as "owner/repository" ({uRepository})', oException=None))
            return False

        self.oSession = requests.Session()
        self.oSession.headers.update({'Accept':'application/vnd.github+json', 'X-GitHub-Api-Version':self.API_VERSION, 'User-Agent':'ORCA'})
        self.dReleaseIds.clear()
        self.dAssetCache.clear()
        self.aCreatedDirs.clear()
        return self.Login(uToken=uToken)

    def DisConnect(self) ->bool:
        try:
            if self.oSession is not None:
                self.oSession.close()
        except Exception as e:
            LogError(uMsg='GitHub: Could not disconnect', oException=e)
            return False
        finally:
            self.oSession = None
            self.bCanWrite = False
            self.bHasToken = False
            self.bConnected = False
            self.uToken = ''
            self.dReleaseIds.clear()
            self.dAssetCache.clear()
            self.aCreatedDirs.clear()
        return True

    def IsConnected(self, *, uRepository: str = '', uToken: Optional[str] = None) -> bool:
        """
        Checks, if there is a successful login. Optionally checks, if it is for the given repository / token.
        No request is sent to GitHub.
        """
        if not self.bConnected or self.oSession is None:
            return False
        if uRepository and uRepository.strip().strip('/') != self.uRepository:
            return False
        if uToken is not None and uToken != self.uToken:
            return False
        return True

    def Login(self,*,uToken:str='') ->bool:
        """
        sets the token and checks the access to the repository.
        Without a token, no API call is made (saves the rate limit of 60 requests per hour):
        the repository is not checked, a wrong repository name will show up on the first download.
        """
        if self.oSession is None:
            self.bConnected = False
            self.uToken = uToken
            return False

        self.bCanWrite = False
        self.bHasToken = bool(uToken)

        if not uToken:
            self.oSession.headers.pop('Authorization', None)
            Logger.debug(f'GitHub repository ({self.uRepository}): no token given, read only access without API login')
            return True

        self.oSession.headers['Authorization'] = f'Bearer {uToken}'

        oResponse:Optional[requests.Response] = self._Request(uMethod='GET', uUrl=f'{self.API_URL}/repos/{self.uRepository}')
        if oResponse is None:
            ShowErrorPopUp(uMessage=LogError(uMsg=f'GitHub: Could not connect to ({self.uRepository})', oException=None))
            return False
        if oResponse.status_code == 200:
            self.bCanWrite = bool(oResponse.json().get('permissions',{}).get('push',False))
            Logger.debug(f'Logged in to GitHub repository ({self.uRepository}), write access: {self.bCanWrite}')
            return True
        if oResponse.status_code == 401:
            uMsg:str = 'GitHub: can\'t login, check the access token'
        elif oResponse.status_code == 404:
            uMsg = f'GitHub: repository ({self.uRepository}) not found, or no access'
        else:
            uMsg = 'GitHub: can\'t login, general failure'
        ShowErrorPopUp(uMessage=self._LogResponseError(uMsg=uMsg, oResponse=oResponse))
        return False

    def DirList(self,oRemotePath:cPath)-> List[cFileName]:
        """
        Get a Directory List (files only, not recursive) from a remote path.
        The root path (no release) is not supported and returns an empty list

        :param cPath oRemotePath
        :return: List of remote file names
        """
        aRet:List[cFileName]    = []
        uRelease:str
        uSubPath:str
        uRelease, uSubPath      = self._SplitPath(oRemotePath)

        Logger.debug(f'Getting Filelist via GitHub from {oRemotePath.unixstring}')
        if not uRelease:
            return aRet

        iReleaseId:Optional[int] = self._GetRelease(uRelease)
        if iReleaseId is None:
            return aRet
        aAssets:Optional[List[Dict]] = self._ListAssets(iReleaseId)
        if aAssets is None:
            return aRet

        for dAsset in aAssets:
            uRelPath:str = self.DecodeName(dAsset.get('name',''))
            uDir:str
            uFileName:str
            uDir, uFileName = self._SplitRelPath(uRelPath)
            if uDir == uSubPath:
                aRet.append(cFileName(f'/{uRelease}/{uRelPath}'))
        return aRet

    def _UploadFile(self,*,oFile:cFileName,oRemotePath:cPath) ->bool:
        """
        uploads a file as release asset. An already existing asset with the same name is replaced.

        :param cFileName oFile: The local file
        :param cPath oRemotePath: The remote path (first folder is the release)
        :return:
        """
        uFileName:str       = oFile.basename
        uRelease:str
        uSubPath:str
        uRelease, uSubPath  = self._SplitPath(oRemotePath)

        if not uRelease:
            LogError(uMsg=f'GitHub: can\'t upload file ({uFileName}), no release folder given', oException=None)
            return False
        if not self._CheckWrite():
            return False

        iReleaseId:Optional[int] = self._GetRelease(uRelease, bCreate=True)
        if iReleaseId is None:
            return False

        uRelPath:str    = f'{uSubPath}/{uFileName}' if uSubPath else uFileName
        uAssetName:str  = self.EncodeName(uRelPath)
        if len(uAssetName) > self.MAX_ASSET_NAME_LENGTH:
            LogError(uMsg=f'GitHub: can\'t upload file ({uRelPath}), encoded name too long', oException=None)
            return False

        Logger.debug(f'Sending {uFileName} via GitHub to {oRemotePath.unixstring}')
        uUrl:str = f'{self.UPLOAD_URL}/repos/{self.uRepository}/releases/{iReleaseId}/assets'
        try:
            # delete an existing asset first, so the file is sent only once
            # (a rejected first upload of a large file can leave the connection hanging)
            dExisting:Optional[Dict] = self._FindAsset(iReleaseId, uRelPath)
            if dExisting is not None:
                if not self._DeleteAsset(iReleaseId=iReleaseId, dAsset=dExisting):
                    return False
            with open(str(oFile),'rb') as oFileHandle:
                for iTry in range(2):
                    oFileHandle.seek(0)
                    oResponse:Optional[requests.Response] = self._Request(uMethod='POST', uUrl=uUrl,
                                                                          dHeaders={'Content-Type':'application/octet-stream'},
                                                                          params={'name':uAssetName, 'label':uRelPath},
                                                                          data=oFileHandle, timeout=self.TRANSFER_TIMEOUT)
                    if oResponse is None:
                        return False
                    if oResponse.status_code == 201:
                        self.dAssetCache.pop(iReleaseId, None)
                        Logger.debug('GitHub: Upload done!')
                        return True
                    if oResponse.status_code == 422 and 'already_exists' in oResponse.text and iTry == 0:
                        # replace the existing asset (like FTP STOR does)
                        dOld:Optional[Dict] = self._FindAsset(iReleaseId, uRelPath, bRefresh=True)
                        if dOld is not None and self._DeleteAsset(iReleaseId=iReleaseId, dAsset=dOld):
                            continue
                    self._LogResponseError(uMsg=f'GitHub: can\'t upload file ({uFileName})', oResponse=oResponse)
                    return False
        except Exception as e:
            LogError(uMsg=f'GitHub: can\'t upload file ({uFileName}), general failure', oException=e)
        return False

    def UploadLocalFile(self,*,oFile:cFileName, oBaseLocalDir:cPath, oBaseRemoteDir:cPath) ->bool:
        """
        Subfunction to upload a local file including sub pathes to a remote folder

        :param cFileName oFile: FileName to Upload
        :param cPath oBaseLocalDir: Local Path
        :param cPath oBaseRemoteDir: Remote Path (first folder below it is NOT special: the first folder
                                     of the resulting remote path is used as release name)
        :return:
        """
        try:
            bRet:bool             = False
            uPath:str             = str(oFile.oPath)
            oRemotePath:cPath     = cPath(uPath.replace(str(oBaseLocalDir), str(oBaseRemoteDir)))

            if not oFile.Exists():
                Logger.warning (f'File no longer exists, ({oFile})!')
                return False

            if self.CreateDir(oPath=oRemotePath):
                bRet = self._UploadFile(oFile=oFile,oRemotePath=oRemotePath)
            return bRet

        except Exception as e:
            LogError(uMsg='Fatal GitHub error',oException=e)
            return False

    def _DownloadFile(self,*,oFnLocalFile:cFileName,oPathRemote:cPath) ->bool:
        """
        downloads a file from a release.

        With a token, the REST API is used (works for private repositories, too).
        Without a token, the public release download URL is used, which does not count against the
        REST API rate limit (no release lookup, no asset listing).

        :param cFileName oFnLocalFile: Local filename to download to, basename will be taken as the original remote filename
        :param cPath oPathRemote: The remote path
        :return:
        """
        uFileName:str       = oFnLocalFile.basename
        uRelease:str
        uSubPath:str
        uRelease, uSubPath  = self._SplitPath(oPathRemote)
        bOk:bool            = False

        Logger.debug(f'Download ({uFileName}) via GitHub from {oPathRemote.unixstring}')
        try:
            if not uRelease:
                LogError(uMsg=f'GitHub: can\'t download file ({uFileName}), no release given', oException=None)
                return False

            #uRelPath:str = f'{uSubPath}/{uFileName}' if uSubPath else uFileName
            uRelPath:str = f'{uSubPath}' if uSubPath else uFileName
            uUrl:str

            if self.bHasToken:
                iReleaseId:Optional[int] = self._GetRelease(uRelease)
                if iReleaseId is None:
                    LogError(uMsg=f'GitHub: can\'t download file ({uFileName}), release not found', oException=None)
                    return False
                dAsset:Optional[Dict] = self._FindAsset(iReleaseId, uRelPath)
                if dAsset is None:
                    LogError(uMsg=f'GitHub: can\'t download file ({uRelPath}), file not found', oException=None)
                    return False
                # The API URL needs the octet-stream header and redirects to the storage server.
                # requests removes the Authorization header automatically when the host changes.
                uUrl = f'{self.API_URL}/repos/{self.uRepository}/releases/assets/{dAsset["id"]}'
            else:
                # public download URL, not counted against the REST API rate limit.
                # The tag and the asset name only contain letters, digits, '.', '-' and '_' (see EncodeName),
                # so no additional quoting is necessary
                uUrl = f'{self.DOWNLOAD_URL}/{self.uRepository}/releases/download/{self._ToTag(uRelease)}/{self.EncodeName(uRelPath)}'

            oResponse:Optional[requests.Response] = self._Request(uMethod='GET',
                                                                  uUrl=uUrl,
                                                                  dHeaders={'Accept':'application/octet-stream'},
                                                                  stream=True, timeout=self.TRANSFER_TIMEOUT)
            if oResponse is None:
                return False
            try:
                if oResponse.status_code != 200:
                    self._LogResponseError(uMsg=f'GitHub: can\'t download file ({uFileName})', oResponse=oResponse)
                    return False
                with open(str(oFnLocalFile), 'wb') as oStream:
                    for bChunk in oResponse.iter_content(chunk_size=self.CHUNK_SIZE):
                        if bChunk:
                            oStream.write(bChunk)
                bOk = True
            finally:
                oResponse.close()
            Logger.debug('GitHub: Download done!')
            return True
        except Exception as e:
            LogError(uMsg=f'GitHub: can\'t Download file ({uFileName}), general failure', oException=e)
        finally:
            if not bOk and os.path.exists(str(oFnLocalFile)):
                # do not leave partial files behind
                try:
                    os.remove(str(oFnLocalFile))
                except Exception:
                    pass
        return False

    def DownloadRemoteFile(self,*,oFnFile:cFileName, oPathLocal:cPath, oPathRemote:cPath) ->bool:
        """
        Subfunction to download a remote file to a local folder

        :param cFileName oFnFile: FileName to Download
        :param cPath oPathLocal: Local Path
        :param cPath oPathRemote: Remote Path (first folder is the release)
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
            LogError(uMsg='Fatal GitHub error',oException=e)
            return False

    def _DeleteFile(self,*,iReleaseId:int, dAsset:Dict) ->bool:
        """
        delete a file (asset) from a release

        :param int iReleaseId: The release id
        :param dict dAsset: The asset dict as returned by GitHub
        :return:
        """
        return self._DeleteAsset(iReleaseId=iReleaseId, dAsset=dAsset)

    def DeleteRemoteFile(self,*,oFile:cFileName, oRemotePath:cPath) ->bool:
        """
        Subfunction to delete one or more files from a remote path. The file name may contain wildcards.

        :param cFileName oFile: FileName to delete
        :param cPath oRemotePath: Remote Path (first folder is the release)
        :return: True, if at least one file matched and all matching files were deleted
        """
        try:
            bFound:bool             = False
            bRet:bool               = True
            uRelease:str
            uSubPath:str
            uRelease, uSubPath      = self._SplitPath(oRemotePath)

            if not uRelease or not self._CheckWrite():
                return False
            iReleaseId:Optional[int] = self._GetRelease(uRelease)
            if iReleaseId is None:
                return False
            aAssets:Optional[List[Dict]] = self._ListAssets(iReleaseId, bRefresh=True)
            if aAssets is None:
                return False

            for dAsset in list(aAssets):
                uDir:str
                uFileName:str
                uDir, uFileName = self._SplitRelPath(self.DecodeName(dAsset.get('name','')))
                if uDir == uSubPath and MatchWildCard(uValue=uFileName,uMatchWithWildCard=oFile.basename):
                    bFound = True
                    if not self._DeleteFile(iReleaseId=iReleaseId, dAsset=dAsset):
                        bRet = False
            return bFound and bRet
        except Exception as e:
            LogError(uMsg='Fatal GitHub error on delete file',oException=e)
            return False
