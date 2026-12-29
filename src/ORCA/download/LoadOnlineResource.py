# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                 import annotations
from typing                     import TYPE_CHECKING
from typing                     import Optional
from typing                     import Union
from typing                     import Dict
from typing                     import Callable

import urllib
from time                       import sleep
from time                       import time
from datetime                   import datetime
from datetime                   import timedelta
import re
from unittest import case
from xml.etree.ElementTree      import Element

from kivy.logger                import Logger
from kivy.event                 import EventDispatcher
from kivy.clock                 import Clock

from kivy.network.urlrequest    import UrlRequest
from ORCA.ui.ProgressBar        import cProgressBar
from ORCA.utils.Zip             import cZipFile
from ORCA.utils.LogError        import LogError
from ORCA.utils.wait.StartWait  import StartWait
from ORCA.utils.wait.StopWait   import StopWait
from ORCA.vars.Access           import SetVar
from ORCA.utils.typeconvert     import ToInt
from ORCA.utils.typeconvert     import ToDic
from ORCA.utils.FileName        import cFileName
from ORCA.utils.Github          import cGithub
from ORCA.utils.DetectUrlType   import DetectUrlType
from ORCA.utils.DetectUrlType   import eAddressType
from ORCA.utils.XML             import LoadXMLFile
from ORCA.utils.Path            import cPath
from ORCA.Globals               import Globals

from ORCA.download.DownloadObject   import cDownLoadObject
from ORCA.download.RegisterDownload import RegisterDownLoad

__all__ = ['cLoadOnlineResource']

if TYPE_CHECKING:
    from ORCA.download.Repository import cRepository


# class to load a web based resource by url (not ftp)
# noinspection PyUnusedLocal
class cLoadOnlineResource(EventDispatcher):
    """ Class for loading a single online resource """
    def __init__(self, *args, **kwargs):
        self.oRepository:Optional[cRepository]     = kwargs.get('oRepository',None)
        kwargs.pop('oRepository',None)

        super(cLoadOnlineResource, self).__init__(*args, **kwargs)
        # noinspection PyUnresolvedReferences
        self.register_event_type('on_download_finished')

        self.bIsLoading:bool                        = False
        self.oRef:Optional[cDownLoadObject]         = None
        self.uTarget:str                            = ''
        self.oFnDest:Optional[cFileName]            = None
        self.bDecode:bool                           = True

        self.uType:str                              = ''
        self.uName:str                              = ''
        self.uVersion:str                           = ''
        self.oReq                                   = None
        self.oProgressBar:Optional[cProgressBar]    = None
        self.bFinished:bool                         = False
        self.bOnError:bool                          = False
        self.bIsLoading:bool                        = False
        self.bFirstMessage:bool                     = True
        self.bRedirect:bool                         = False
        self.uUrl:str                               = ''
        self.bStopWait:bool                         = False
        self.iLastProgress:int                      = 0
        self.vResult                                = None
        self.oLastReaction                          = time()
        self.fTimeout:float
        self.pUpdate_Screen: Optional[Callable]     = None
        self.uVarFlagName: str                      = ''
        self.oGithub: Optional[cGithub]             = None

    def LoadSingleResource(self, *, vRef:Union[str,cDownLoadObject], oProgressBar:Optional[cProgressBar]=None, dHeaders:Dict={},uVarFlagName: str='', pUpate_Screen: Optional[Callable]=None) -> bool:
        """
        Loads a single resource by web
        dispatches on_download_finished when finished
        """

        if type(vRef) == str:
            self.oRef           = cDownLoadObject()
            self.oRef.FromString(uPars=vRef)
        else:
            self.oRef = vRef


        #todo find a way to identify single file downlaod for the timeout
        if oProgressBar is None:
            self.fTimeout = 120.0
        else:
            self.fTimeout = 120.0

        uUrl:str                                = self.oRef.dPars['Url']
        self.uTarget                            = self.oRef.dPars['Target']
        self.uType                              = self.oRef.dPars['Type']
        self.uName                              = self.oRef.dPars['Name']
        self.uVersion                           = self.oRef.dPars['Version']
        self.bDecode                            = self.oRef.dPars['Decode']
        self.oFnDest                            = None
        if self.oRef.dPars['Dest']!='':
            self.oFnDest=cFileName(self.oRef.dPars['Dest'])
        else:
            self.oFnDest = None

        self.oReq                               = None
        self.oProgressBar:Optional[cProgressBar]= oProgressBar
        self.bFinished:bool                     = False
        self.bOnError:bool                      = False
        self.bIsLoading:bool                    = True
        self.bFirstMessage:bool                 = True
        self.bRedirect                          = False
        self.iLastProgress:int                  = 0
        self.vResult                            = None
        self.pUpdate_Screen                     = pUpate_Screen
        self.uVarFlagName                       = uVarFlagName
        iCount: int
        uOldUrl:str=''
        self.oLastReaction                      = time()
        self.uUrl:str                           = urllib.parse.quote(uUrl, safe='%/:=&?~#+!$,;\'@()*[]')
        uUrl:str=self.uUrl

        try:

            match DetectUrlType(self.uUrl)[0]:
                case eAddressType.SCRIPT:
                    return self.LoadSingleFileByScript(vRef=self.oRef, oProgressBar=oProgressBar)
                case eAddressType.GITHUB:
                    return self.LoadSingleFileByGithub(vRef=self.oRef, oProgressBar=oProgressBar)
                case eAddressType.FTP | eAddressType.UNKNOWN:
                    raise Exception(f'LoadOnlineResource: Wrong URL [{self.uUrl}]')
                case eAddressType.HTTP:
                    pass
                case _:
                    raise Exception(f'LoadOnlineResource: Wrong URL [{self.uUrl}]')

            StartWait()
            if self.oFnDest is not None:
                Logger.debug(f'LoadOnlineResource: Downloading [{uUrl}] to [{self.oFnDest}]')
            else:
                Logger.debug(f'LoadOnlineResource: Downloading [{uUrl}]')
            # noinspection PyUnresolvedReferences

            iCount = 0
            while True:
                # todo: fix orcaremote ssl problem and remove verify=false

                if uOldUrl!=uUrl or True:
                    iCount += 1
                    if iCount >= 10:
                        Logger.error("Too many redirects, aborting")
                        StopWait()
                        return False

                    uOldUrl = uUrl
                    if self.oFnDest is not None:
                        self.oReq = UrlRequest(uUrl, verify=False, on_success=self.OnSuccess, on_failure=self.OnFailure, on_error=self.OnError, on_progress=self.OnProgress, decode=False, file_path=str(self.oFnDest), debug=False, req_headers=dHeaders)
                    else:
                        self.oReq = UrlRequest(uUrl, verify=False, on_success=self.OnSuccess, on_failure=self.OnFailure, on_error=self.OnError, on_progress=self.OnProgress, decode=self.bDecode, debug=False, req_headers=dHeaders)

                while True:
                    if self.bOnError:
                        return False
                    match self.oReq.resp_status:
                        case 200:
                            # if self.oReq.is_finished:
                            if self.bFinished:
                                if self.oFnDest is not None:
                                    Logger.debug(f'File downloaded at {self.oFnDest}')
                                else:
                                    Logger.debug(f'Request Finished')
                                    self.vResult = self.oReq.result
                                    if self.uVarFlagName:
                                        SetVar(uVarName=self.uVarFlagName, oVarValue='finished')
                                return True
                        case 302:
                            dHeaders:Dict = self.oReq.resp_headers
                            uUrl = dHeaders.get('Location') or dHeaders.get('location')
                            if uUrl:
                                Logger.debug(f'Redirecting to -> {uUrl}')
                                self.bFirstMessage = True
                                self.bRedirect = True
                                break
                            else:
                                raise(RuntimeError("No Redirect found"))
                        case None:
                            self.NewWait(10)
                            # wait can have an undefintive loop , so don't call it (kivy error)
                            # self.oReq.wait()
                            if self.oLastReaction+self.fTimeout < time():
                                raise (RuntimeError("Timeout"))
                        case _:
                            raise (ValueError(f"unknown return code {self.oReq.resp_status}"))

        except Exception as e:
            LogError(uMsg=f'Can\'t load online resource: {self.uUrl} to {self.oFnDest}', oException=e)
            self.bFinished  = True
            self.bOnError   = True
            self.bIsLoading = False
            StopWait()
            SetVar(uVarName = 'DOWNLOADERROR', oVarValue = '1')
            # noinspection PyUnresolvedReferences
            self.dispatch('on_download_finished')
            if uVarFlagName:
                SetVar(uVarName=self.uVarFlagName, oVarValue='finished')
            return False

    def OnError(self,request,result) -> None:
        """ Handle an FTP error event """
        self.OnFailure(request,result)

    def OnFailure(self,request,result) -> None:
        """ Handle an FTP Failure event """
        self.bFinished = True
        self.bOnError  = True
        if self.oFnDest is not None:
            self.oFnDest.Delete()
            LogError(uMsg=f'Can\'t load online resource OnFailure: {self.uUrl} to {self.oFnDest} [{result}]')
        else:
            LogError(uMsg=f'Can\'t load online resource OnFailure: {self.uUrl} [{result}]')
        self.OnSuccess(None,None)
        self.bIsLoading=False
        SetVar(uVarName = 'DOWNLOADERROR', oVarValue = '1')
        StopWait()
        self.bStopWait = True
        return

    def OnProgress(self,request,iCurrentSize:int,iTotalSize:int) -> None:
        """ Updates the progressbar  """
        self.bIsLoading = True
        iProgress:int=0
        try:
            if self.oProgressBar:
                if self.bFirstMessage:
                    self.bFirstMessage=False
                    self.oProgressBar.SetMax(iTotalSize)
                    self.oProgressBar.Update(iCurrentSize)

                if self.oProgressBar.bCancel:
                    self.bFinished = True
                    self.bOnError  = True
                    self.oFnDest.Delete()
                    self.OnSuccess(None,None)
                    return

                self.oProgressBar.Update(iCurrentSize)
                if self.pUpdate_Screen:
                    Clock.schedule_once(self.pUpdate_Screen, 0)

                if iTotalSize>0 and iCurrentSize>0:
                    iProgress=int(iTotalSize/iCurrentSize)
                if iProgress!=self.iLastProgress or iCurrentSize==0:
                    self.iLastProgress=iProgress
                    # EventLoop.idle()

            self.oLastReaction = time()
        except Exception as e:
            LogError(uMsg=f'Can\'t load online resource LSF, Error in OnProgress: {self.uUrl} to {self.oFnDest}', oException=e)


    def OnSuccess(self,request,result) -> None:
        """ Handles when the download of a single file finishes  """
        self.bIsLoading=False
        # noinspection PyUnresolvedReferences
        self.dispatch('on_download_finished')
        self.bFinished = True

        if self.oFnDest is not None:
            if not self.oFnDest.Exists():
                Logger.error(f'Target File not found: {self.oFnDest}')
                self.bOnError = True

        if not self.bOnError:
            self.Finish()
        StopWait()
        self.bStopWait = True
        if self.uVarFlagName:
            SetVar(uVarName=self.uVarFlagName,oVarValue='finished')


    def on_download_finished(self) -> None:
        """ blank function for dispatcher """
        pass

    def Finish(self) -> bool:
        """ Finish loading """

        oET_Root:Element

        if self.oRepository is not None:
            if self.oRef.dPars['Finalize']=='REPOSITORY XML':
                try:
                    oET_Root = LoadXMLFile(oFile=self.oFnDest, bNoCache=True)
                    if not oET_Root is None:
                        self.oRepository.ParseFromXMLNode(oXMLNode=oET_Root, uSource=self.oRef.dPars.get('Source',''))
                except Exception as e:
                    LogError(uMsg='Can\'t parse repository:'+self.uUrl,oException=e)
                    SetVar(uVarName=self.uVarFlagName, oVarValue='finished')
                    return True
            if self.oRef.dPars['Finalize']=='FILE ZIP':
                try:
                    if not self.bOnError:
                        if self.uTarget.startswith('.') or '..' in self.uTarget:
                            LogError(uMsg='All destination pathes must be inside the ORCA directory, absolute pathes are not allowed!:'+self.uTarget)
                        else:
                            oZipFile:cZipFile = cZipFile('').ImportFullPath(uFnFullName=str(self.oFnDest))
                            if oZipFile.IsZipFile():
                                if not Globals.bProtected:
                                    oZipFile.Unzip(cPath('$var(APPLICATIONPATH)/'+self.uTarget))
                                else:
                                    LogError(uMsg='Protected: Nothing will be unzipped')
                            else:
                                if oZipFile.Exists():
                                    Logger.error(f'Failed to unzip: {oZipFile}')
                                else:
                                    Logger.error(f'Failed to download zip: {oZipFile}')
                                    #todo: handle unzipped files
                            oZipFile.Delete()
                    Logger.debug(f'LoadOnlineResource: Finished download Resource  [{self.uType}][{self.uName}]')
                    RegisterDownLoad(uType=self.uType,uName=self.uName,iVersion=ToInt(self.uVersion),uSource=self.oRef.dPars.get('Source',''))
                except Exception as e:
                    SetVar(uVarName=self.uVarFlagName, oVarValue='finished')
                    LogError(uMsg='Can\'t unpack resources:'+self.uUrl,oException=e)
        if self.uVarFlagName:
            SetVar(uVarName=self.uVarFlagName,oVarValue='finished')
        return True

    def LoadSingleFileByScript(self,*,vRef:Union[str,cDownLoadObject],oProgressBar:Optional[cProgressBar]=None) -> bool:
        # StartWait()
        try:
            dParams= ToDic(vRef.dPars['Url'])
            dParams['caller']='repository'
            dParams['progressbar']=oProgressBar
            uScriptName=dParams['scriptname']
            dResult: Dict = Globals.oScripts.RunScript(uScriptName, **dParams)
            return True
        except Exception as e:
            LogError(uMsg=f'Can\'t load online resource by script: {self.uUrl} to {self.oFnDest}', oException=e)
            self.bFinished = True
            self.bOnError = True
            self.bIsLoading = False
            StopWait()
            self.bStopWait = True
            SetVar(uVarName='DOWNLOADERROR', oVarValue='1')
            # noinspection PyUnresolvedReferences
            self.dispatch('on_download_finished')
            return False

    def LoadSingleFileByGithub(self, *, vRef: Union[str, cDownLoadObject], oProgressBar: Optional[cProgressBar] = None) -> bool:
        try:
            if self.oGithub is None:
                self.oGithub = cGithub()
            uRepository, uUrl = vRef.dPars['Url'].split(':', 1)
            if self.oGithub.uRepository != uRepository:
                self.oGithub.Connect(uRepository=uRepository)

            oPathRemote = cFileName(uUrl).oPath
            self.oGithub.DownloadRemoteFile(oFnFile=self.oFnDest, oPathRemote=cFileName(uUrl), oPathLocal=self.oFnDest.oPath)
            self.Finish()
            return True
        except Exception as e:
            LogError(uMsg=f'Can\'t load online resource by Github: {self.uUrl} to {self.oFnDest}', oException=e)
            self.bFinished = True
            self.bOnError = True
            self.bIsLoading = False
            StopWait()
            self.bStopWait = True
            SetVar(uVarName='DOWNLOADERROR', oVarValue='1')
            # noinspection PyUnresolvedReferences
            self.dispatch('on_download_finished')
            return False

    def NewWait(self,delay:float) -> None:
        oWaitStartTime = datetime.now()
        oWaitEndTime = oWaitStartTime + timedelta(milliseconds=delay*1000)
        self.bStopWait = False

        while datetime.now() < oWaitEndTime:
            if self.oReq.resp_status==302:
                self.bStopWait=False
                break
            self.oReq._dispatch_result(delay)
            sleep(0.01)
            if self.bStopWait:
                self.bStopWait=False
                break
