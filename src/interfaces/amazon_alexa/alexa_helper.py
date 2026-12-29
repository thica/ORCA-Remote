# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2026-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Unofficial Amazon Alexa access (the same web api as the Alexa app uses)

The login flow and the constants follow the project aioamazondevices (Apache-2.0)
https://github.com/chemelli74/aioamazondevices

Login: ORCA creates a login link (PKCE). The user logs in on the real Amazon page in his own browser
and passes the address of the final page (it contains a one time code) back to ORCA.
ORCA registers itself as a device and keeps only the refresh token. The password is never seen by ORCA.

All network requests run in one background thread (no blocking of the main thread).
There are no timers: cookies are refreshed on demand (ORCA might sleep for days on Android).
"""

from __future__  import annotations
from typing      import Callable
from typing      import Dict
from typing      import List
from typing      import Optional

import base64
import hashlib
import json
import queue
import secrets
import threading
import time
import uuid
from urllib.parse import parse_qs
from urllib.parse import urlencode
from urllib.parse import urlparse

import requests
from kivy.logger import Logger

from ORCA.Globals    import Globals
from ORCA.utils.Path import cPath
from ORCA.utils.FileName import cFileName

uAppName:str            = 'Amazon Alexa'
uAppVersion:str         = '2.2.798175.0'
uDeviceType:str         = 'A2IVLV5VM2W81'
uClientOs:str           = '27.3'
uMapSdkVersion:str     = '6.20.0'
uLibraryAppName:str    = 'ORCA'
uUserAgentBrowser:str          = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36'
uUserAgentAmazon:str           = f'AmazonWebView/{uAppName}/{uAppVersion}/iOS/{uClientOs}/iPhone'
uUrlApi:str             = 'https://api.amazon.com'
uUrlSignIn:str          = 'https://www.amazon.com/ap/signin'
uUrlReturn:str          = 'https://www.amazon.com/ap/maplanding'

fCookieMaxAge:float     = 3600.0    # cookies older than this are refreshed (on demand)
fDeviceListMaxAge:float = 600.0     # the device list is reloaded after this time (on demand)
fRequestTimeOut:float   = 20.0
# a pending login (link created, final page not entered yet) is reused for this time
fPendingLoginMaxAge:float = 1800.0
# waits (seconds) before the retries of a text command, if Amazon answers with HTTP 429 (rate limit)
aRateLimitRetryWaits:List[float] = [2.0, 5.0]
# device families without (useful) voice output: VOX = Alexa app, WHA = speaker group. Unknown families count as not mute
aMuteFamilies:List[str] = ['VOX', 'WHA']
# player states of /api/np/player, which are passed on. Other states (and no player) are reported as IDLE
aPlayerStates:List[str] = ['PLAYING', 'PAUSED', 'BUFFERING']


class cAlexaRateLimit(Exception):
    """ Amazon rejected the command: too many requests (HTTP 429) """
    pass


class cAlexaLoginRequired(Exception):
    """ Raised, if there is no (valid) login """
    pass


def GetAccountFolder() -> cPath:
    """ Returns the folder of the account file (one Amazon account per ORCA installation) """
    return Globals.oPathGlobalSettingsInterfaces + 'amazon_alexa'


def GetAccountFileName() -> cFileName:
    """ Returns the account file (contains the refresh token: private!) """
    return cFileName(GetAccountFolder()) + 'alexa_account.json'


def IsLoginLink(uText:str) -> bool:
    """ True, if the text is the login link (entered by mistake instead of the address of the final page) """
    return uText.strip().startswith(uUrlSignIn)

def IsFinalPageAddress(uText:str) -> bool:
    """ True, if the text is the address of the final page after the login """
    uText = uText.strip()
    return uText.startswith(uUrlReturn) and 'openid.oa2.authorization_code=' in uText

def NormalizeDeviceName(uName:str) -> str:
    """ Device names are embedded unescaped into the JSON of the settings page: no double quotes, no backslashes """
    return uName.replace('"', "'").replace('\\', '/')

def GetDeviceSortKey(dDevice:Dict) -> str:
    return dDevice.get('accountName', '').lower()

def IsMuteDevice(dDevice:Dict) -> bool:
    return dDevice.get('deviceFamily', '') in aMuteFamilies

def GetSelectableDevices(aDevices:List[Dict], uOwnSerial:str) -> List[Dict]:
    """ Returns the devices, which can receive text commands, sorted by name. ORCA itself (own registration) is removed """
    aRet:List[Dict] = []
    for dDevice in aDevices:
        if uOwnSerial == '' or dDevice.get('serialNumber', '') != uOwnSerial:
            aRet.append(dDevice)
    return sorted(aRet, key=GetDeviceSortKey)

def RemoveNameSuffix(uName:str) -> str:
    """ Removes a trailing ' (...)', eg the mute marker of the device selection. Returns '' if there is none """
    iPos:int = uName.rfind(' (')
    if uName.endswith(')') and iPos > 0:
        return uName[:iPos]
    return ''

def BuildClientId(uSerial:str) -> str:
    """ Builds the OAuth client id from the device serial """
    return (uSerial.encode() + b'#' + uDeviceType.encode()).hex()

def GetText(dDict:Optional[Dict], uKey:str) -> str:
    """ Returns a dict value as text, '' for a missing value or None """
    if not dDict:
        return ''
    vValue = dDict.get(uKey)
    if vValue is None:
        return ''
    return str(vValue)

def ParsePlayerStatus(dResponse:Dict) -> Dict[str,str]:
    """ Extracts the player status from the answer of /api/np/player. Unknown states and no player count as IDLE """
    dInfo:Dict      = dResponse.get('playerInfo') or {}
    dText:Dict      = dInfo.get('infoText') or {}
    dVolume:Dict    = dInfo.get('volume') or {}
    uState:str      = GetText(dInfo, 'state')
    uMuted:str      = '0'
    if uState not in aPlayerStates:
        uState = 'IDLE'
    if dVolume.get('muted'):
        uMuted = '1'
    return {'state':    uState,
            'title':    GetText(dText, 'title'),
            'artist':   GetText(dText, 'subText1'),
            'album':    GetText(dText, 'subText2'),
            'provider': GetText(dInfo.get('provider'), 'providerName'),
            'volume':   GetText(dVolume, 'volume'),
            'muted':    uMuted}


class cJob:
    """ A job for the worker thread """
    def __init__(self, *, fktJob:Callable, dKwArgs:Dict) -> None:
        self.fktJob:Callable = fktJob
        self.dKwArgs:Dict    = dKwArgs

    def Run(self) -> None:
        self.fktJob(**self.dKwArgs)


class cAlexaAccount:
    """ The Amazon account of this ORCA installation, the session and the worker thread (singleton) """

    def __init__(self) -> None:
        self.oLock:threading.Lock                   = threading.Lock()
        self.oQueue:queue.Queue                     = queue.Queue()
        self.oThread:Optional[threading.Thread]     = None
        self.dAccount:Dict                          = {}
        self.uPendingSerial:str                     = ''
        self.uPendingVerifier:str                   = ''
        self.uPendingUrl:str                        = ''
        self.fPendingTime:float                     = 0.0
        self.oSession:Optional[requests.Session]    = None
        self.fCookieTime:float                      = 0.0
        self.uCustomerId:str                        = ''
        self.aDevices:List[Dict]                    = []
        self.fDeviceTime:float                      = 0.0
        self.uSessionDomain:str                     = ''
        self.bLoginRequired:bool                    = False
        self.bDeviceListRequested:bool              = False
        self.LoadAccount()

    # ---- account file ----

    def LoadAccount(self) -> None:
        """ Loads the account file. If there is none, an account file in the download folder is imported (copied from an other ORCA installation) """
        oFnAccount:cFileName = GetAccountFileName()
        if not oFnAccount.Exists():
            oFnImport:cFileName = cFileName(Globals.oPathUserDownload) + 'alexa_account.json'
            if oFnImport.Exists():
                try:
                    GetAccountFolder().Create()
                    oFnImport.Copy(oNewFile=oFnAccount)
                    Logger.info(f'AlexaHelper: Account file imported from {oFnImport.string}')
                except Exception as e:
                    Logger.error(f'AlexaHelper: Can\'t import account file {oFnImport.string}: {str(e)}')
        self.dAccount = {}
        if oFnAccount.Exists():
            try:
                with open(oFnAccount.string, 'r', encoding='utf-8') as oFile:
                    self.dAccount = json.load(oFile)
            except Exception as e:
                Logger.error(f'AlexaHelper: Can\'t read account file {oFnAccount.string}: {str(e)}')
                self.dAccount = {}

    def SaveAccount(self) -> None:
        oFnAccount:cFileName = GetAccountFileName()
        GetAccountFolder().Create()
        with open(oFnAccount.string, 'w', encoding='utf-8') as oFile:
            json.dump(self.dAccount, oFile, indent=1)

    def IsLoggedIn(self) -> bool:
        return self.dAccount.get('refresh_token', '') != '' and not self.bLoginRequired

    def GetDeviceName(self) -> str:
        """ The name, under which ORCA is registered at Amazon """
        return self.dAccount.get('device_name', '')

    def GetDeviceList(self) -> List[Dict]:
        """ The devices from the last device list: [{'name': str, 'mute': bool}], sorted by name (stored in the account file, no network access) """
        return list(self.dAccount.get('alexa_devices', []))

    def SaveDeviceList(self, aDevices:List[Dict]) -> None:
        """ Stores the names of the selectable devices and their mute flag in the account file, if they have changed """
        aList:List[Dict] = []
        for dDevice in GetSelectableDevices(aDevices, self.dAccount.get('device_serial', '')):
            aList.append({'name': NormalizeDeviceName(dDevice.get('accountName', '')), 'mute': IsMuteDevice(dDevice)})
        with self.oLock:
            if self.dAccount.get('refresh_token', '') != '' and self.dAccount.get('alexa_devices') != aList:
                self.dAccount['alexa_devices'] = aList
                # the list of an earlier version
                self.dAccount.pop('echo_devices', None)
                self.SaveAccount()
                Logger.debug(f'AlexaHelper: Device list saved ({len(aList)} devices)')

    def Logout(self) -> None:
        """ Deletes the local account (the device must be removed in the Amazon account by the user) """
        with self.oLock:
            oFnAccount:cFileName = GetAccountFileName()
            if oFnAccount.Exists():
                oFnAccount.Delete()
            self.dAccount = {}
            self.ResetSession()
            self.bDeviceListRequested = False
        Logger.info('AlexaHelper: Logged out (local account deleted)')

    def ResetSession(self) -> None:
        self.oSession       = None
        self.fCookieTime    = 0.0
        self.uCustomerId    = ''
        self.aDevices       = []
        self.fDeviceTime    = 0.0
        self.uSessionDomain = ''

    # ---- worker thread ----

    def AddJob(self, *, fktJob:Callable, dKwArgs:Dict) -> None:
        """ Queues a job for the worker thread (all network requests run there) """
        with self.oLock:
            if self.oThread is None or not self.oThread.is_alive():
                self.oThread = threading.Thread(target=self.Worker, name='AlexaWorker', daemon=True)
                self.oThread.start()
        self.oQueue.put(cJob(fktJob=fktJob, dKwArgs=dKwArgs))

    def Worker(self) -> None:
        while True:
            oJob:cJob = self.oQueue.get()
            try:
                oJob.Run()
            except Exception as e:
                Logger.error(f'AlexaHelper: Job failed: {str(e)}')

    # ---- login ----

    # the checks as methods: the interface gets only the account object (module loaded by the module loader)
    # noinspection PyMethodMayBeStatic
    def IsLoginLink(self, uText:str) -> bool:
        return IsLoginLink(uText)

    # noinspection PyMethodMayBeStatic
    def IsFinalPageAddress(self, uText:str) -> bool:
        return IsFinalPageAddress(uText)

    def HasPendingLogin(self) -> bool:
        """ True, if a login link has been created recently and the login is not finished yet """
        return self.uPendingUrl != '' and time.time() - self.fPendingTime < fPendingLoginMaxAge

    def LoginStart(self) -> str:
        """ Creates the login link (no network access). The secret verifier stays in this ORCA instance.
        A pending login is reused: a new link would make the final page of the previous link useless """
        if self.HasPendingLogin():
            return self.uPendingUrl
        self.uPendingSerial   = uuid.uuid4().hex.upper()
        byVerifier:bytes      = base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b'=')
        byChallenge:bytes     = base64.urlsafe_b64encode(hashlib.sha256(byVerifier).digest()).rstrip(b'=')
        self.uPendingVerifier = byVerifier.decode()
        dParams:Dict[str,str] = {
            'openid.return_to':                 uUrlReturn,
            'openid.oa2.code_challenge_method': 'S256',
            'openid.assoc_handle':              'amzn_dp_project_dee_ios',
            'openid.identity':                  'http://specs.openid.net/auth/2.0/identifier_select',
            'pageId':                           'amzn_dp_project_dee_ios',
            'accountStatusPolicy':              'P1',
            'openid.claimed_id':                'http://specs.openid.net/auth/2.0/identifier_select',
            'openid.mode':                      'checkid_setup',
            'openid.ns.oa2':                    'http://www.amazon.com/ap/ext/oauth/2',
            'openid.oa2.client_id':             'device:' + BuildClientId(self.uPendingSerial),
            'language':                         'en_US',
            'openid.ns.pape':                   'http://specs.openid.net/extensions/pape/1.0',
            'openid.oa2.code_challenge':        byChallenge.decode(),
            'openid.oa2.scope':                 'device_auth_access',
            'openid.ns':                        'http://specs.openid.net/auth/2.0',
            'openid.pape.max_auth_age':         '0',
            'openid.oa2.response_type':         'code',
        }
        self.uPendingUrl  = uUrlSignIn + '?' + urlencode(dParams)
        self.fPendingTime = time.time()
        return self.uPendingUrl

    def LoginFinish(self, *, uFinalUrl:str, uDomain:str, fktResult:Callable) -> None:
        """ Queues the registration. fktResult(bOk:bool, uInfo:str) is called in the worker thread """
        self.AddJob(fktJob=self._LoginFinish, dKwArgs={'uFinalUrl': uFinalUrl, 'uDomain': uDomain, 'fktResult': fktResult})

    def _LoginFinish(self, *, uFinalUrl:str, uDomain:str, fktResult:Callable) -> None:
        aCode:List[str] = parse_qs(urlparse(uFinalUrl.strip()).query).get('openid.oa2.authorization_code', [])
        if len(aCode) == 0:
            if IsLoginLink(uFinalUrl):
                fktResult(False, 'the login link has been entered instead of the address of the final page')
            else:
                fktResult(False, 'no openid.oa2.authorization_code in the address')
            return
        if self.uPendingVerifier == '':
            fktResult(False, 'no pending login, please start the login again')
            return
        dBody:Dict = {
            'requested_extensions': ['device_info', 'customer_info'],
            'cookies': {'website_cookies': [], 'domain': f'.amazon.{uDomain}'},
            'registration_data': {
                'domain':           'Device',
                'app_version':      uAppVersion,
                'device_type':      uDeviceType,
                'device_name':      f'%FIRST_NAME%\u0027s%DUPE_STRATEGY_1ST%{uLibraryAppName}',
                'os_version':       uClientOs,
                'device_serial':    self.uPendingSerial,
                'device_model':     'iPhone',
                'app_name':         uLibraryAppName,
                'software_version': '1',
            },
            'auth_data': {
                'use_global_authentication': 'true',
                'client_id':                 BuildClientId(self.uPendingSerial),
                'authorization_code':        aCode[0],
                'code_verifier':             self.uPendingVerifier,
                'code_algorithm':            'SHA-256',
                'client_domain':             'DeviceLegacy',
            },
            'user_context_map':     {'frc': base64.b64encode(secrets.token_bytes(313)).decode().rstrip('=')},
            'requested_token_type': ['bearer', 'mac_dms', 'website_cookies', 'store_authentication_cookie'],
        }
        try:
            oResp:requests.Response = requests.post(uUrlApi + '/auth/register', json=dBody, timeout=fRequestTimeOut, headers={'User-Agent': uUserAgentBrowser, 'Accept-Charset': 'utf-8'})
            dJson:Dict = oResp.json()
        except Exception as e:
            fktResult(False, f'register request failed: {str(e)}')
            return
        if oResp.status_code != 200:
            fktResult(False, f'register failed (HTTP {oResp.status_code}): {json.dumps(dJson.get("response", {}).get("error", dJson))[:300]}')
            return
        dSuccess:Dict = dJson['response']['success']
        dTokens:Dict  = dSuccess['tokens']
        with self.oLock:
            self.dAccount = {
                'refresh_token':  dTokens['bearer']['refresh_token'],
                'device_serial':  self.uPendingSerial,
                'device_name':    dSuccess['extensions']['device_info'].get('device_name', ''),
                'home_region':    dSuccess['extensions']['customer_info'].get('home_region', ''),
                'session_token':  dTokens.get('store_authentication_cookie', {}).get('cookie', ''),
                'registered':     time.time(),
            }
            self.SaveAccount()
            self.ResetSession()
            self.bLoginRequired       = False
            self.bDeviceListRequested = False
            self.uPendingVerifier     = ''
            self.uPendingUrl          = ''
        Logger.info(f'AlexaHelper: Registered at Amazon as device "{self.dAccount["device_name"]}"')
        fktResult(True, self.dAccount['device_name'])

    # ---- session (worker thread only) ----

    def EnsureSession(self, *, uDomain:str, uLocale:str) -> requests.Session:
        """ Returns a session with valid cookies. Refreshes the cookies from the refresh token, if required """
        if self.dAccount.get('refresh_token', '') == '':
            raise cAlexaLoginRequired('not logged in')
        if self.oSession is not None and self.uSessionDomain == uDomain and time.time() - self.fCookieTime < fCookieMaxAge:
            return self.oSession

        dData:Dict[str,str] = {
            'app_name':             uAppName,
            'app_version':          uAppVersion,
            'di.sdk.version':       uMapSdkVersion,
            'source_token':         self.dAccount['refresh_token'],
            'package_name':         'com.amazon.echo',
            'di.hw.version':        'iPhone',
            'platform':             'iOS',
            'requested_token_type': 'auth_cookies',
            'source_token_type':    'refresh_token',
            'di.os.name':           'iOS',
            'di.os.version':        uClientOs,
            'current_version':      uMapSdkVersion,
            'previous_version':     uMapSdkVersion,
            'domain':               f'www.amazon.{uDomain}',
        }
        oResp:requests.Response = requests.post(uUrlApi + '/auth/token', data=dData, timeout=fRequestTimeOut, headers={'User-Agent': uUserAgentBrowser, 'Accept-Language': uLocale})
        if 400 <= oResp.status_code < 500:
            self.bLoginRequired = True
            raise cAlexaLoginRequired(f'refresh token not accepted (HTTP {oResp.status_code})')
        if oResp.status_code != 200:
            raise Exception(f'auth/token failed: HTTP {oResp.status_code}')

        oSession:requests.Session = requests.Session()
        oSession.headers.update({'User-Agent': uUserAgentBrowser, 'Accept-Language': uLocale, 'Accept-Charset': 'utf-8'})
        for uCookieDomain, aCookies in oResp.json()['response']['tokens']['cookies'].items():
            for dCookie in aCookies:
                oSession.cookies.set(dCookie['Name'], dCookie['Value'].replace('"', ''), domain=uCookieDomain)
        if self.dAccount.get('session_token', '') != '':
            oSession.cookies.set('session-token', self.dAccount['session_token'], domain=f'.amazon.{uDomain}')
        oSession.cookies.set('lc-acbit', uLocale, domain=f'.amazon.{uDomain}')
        # the csrf cookie is set by any request to the alexa site, it must be sent back as header
        oSession.get(f'https://alexa.amazon.{uDomain}/api/language', timeout=fRequestTimeOut)
        uCsrf:Optional[str] = oSession.cookies.get('csrf')
        if uCsrf:
            oSession.headers['csrf'] = uCsrf
        else:
            Logger.warning('AlexaHelper: No csrf cookie received')

        self.oSession       = oSession
        self.fCookieTime    = time.time()
        self.uSessionDomain = uDomain
        self.uCustomerId    = ''
        Logger.debug('AlexaHelper: Cookies refreshed')
        return oSession

    def GetCustomerId(self, *, oSession:requests.Session, uDomain:str) -> str:
        if self.uCustomerId == '':
            oResp:requests.Response = oSession.get(f'https://alexa.amazon.{uDomain}/api/users/me', timeout=fRequestTimeOut)
            if oResp.status_code != 200:
                raise Exception(f'users/me failed: HTTP {oResp.status_code}')
            self.uCustomerId = oResp.json()['id']
        return self.uCustomerId

    def GetDevices(self, *, oSession:requests.Session, uDomain:str, bForce:bool=False) -> List[Dict]:
        """ Returns the devices with a microphone (Echos), cached """
        if bForce or len(self.aDevices) == 0 or time.time() - self.fDeviceTime > fDeviceListMaxAge:
            oResp:requests.Response = oSession.get(f'https://alexa.amazon.{uDomain}/api/devices-v2/device', timeout=fRequestTimeOut, headers={'User-Agent': uUserAgentAmazon})
            if oResp.status_code != 200:
                raise Exception(f'devices failed: HTTP {oResp.status_code}')
            aDevices:List[Dict] = []
            for dDevice in oResp.json().get('devices', []):
                if dDevice and 'MICROPHONE' in dDevice.get('capabilities', []):
                    aDevices.append(dDevice)
            self.aDevices    = aDevices
            self.fDeviceTime = time.time()
            self.SaveDeviceList(aDevices)
        return self.aDevices

    def FindDevice(self, *, oSession:requests.Session, uDomain:str, uDeviceName:str) -> Dict:
        """ Finds a device by its name (case insensitive), the name might have a suffix like ' (mute)'. 'first' or '' returns the first online device, which is not mute """
        uSearchName:str  = NormalizeDeviceName(uDeviceName).lower()
        # the device selection adds a mute marker in the language of the user: the name without it is tried as well
        uSearchName2:str = RemoveNameSuffix(uSearchName)
        for bForce in (False, True):
            aDevices:List[Dict] = self.GetDevices(oSession=oSession, uDomain=uDomain, bForce=bForce)
            if uSearchName == '' or uSearchName == 'first':
                for dDevice in GetSelectableDevices(aDevices, self.dAccount.get('device_serial', '')):
                    if dDevice.get('online') and not IsMuteDevice(dDevice):
                        return dDevice
            else:
                for uName in (uSearchName, uSearchName2):
                    for dDevice in aDevices:
                        if uName != '' and NormalizeDeviceName(dDevice.get('accountName', '')).lower() == uName:
                            return dDevice
        raise Exception(f'Alexa device not found (or no device online): "{uDeviceName}"')

    def RefreshDeviceList(self, *, uDomain:str, uLocale:str) -> None:
        """ Queues the reload of the device list (eg after the login), which stores the device names """
        self.bDeviceListRequested = True
        self.AddJob(fktJob=self._RefreshDeviceList, dKwArgs={'uDomain': uDomain, 'uLocale': uLocale})

    def RefreshDeviceListOnce(self, *, uDomain:str, uLocale:str) -> None:
        """ Reloads the device list once per app run in the background, only if logged in (never starts a login) """
        if self.bDeviceListRequested or not self.IsLoggedIn():
            return
        Logger.debug('AlexaHelper: Loading the device list in the background')
        self.RefreshDeviceList(uDomain=uDomain, uLocale=uLocale)

    def _RefreshDeviceList(self, *, uDomain:str, uLocale:str) -> None:
        try:
            oSession:requests.Session = self.EnsureSession(uDomain=uDomain, uLocale=uLocale)
            self.GetDevices(oSession=oSession, uDomain=uDomain, bForce=True)
            Logger.debug(f'AlexaHelper: Device list loaded ({len(self.GetDeviceList())} devices)')
        except Exception as e:
            Logger.warning(f'AlexaHelper: Can\'t load the device list: {str(e)}')

    # ---- commands ----

    def SendTextCommand(self, *, uText:str, uDeviceName:str, uDomain:str, uLocale:str, fktError:Callable) -> None:
        """ Queues a text command. Syntax of uText: 'text' or 'device name|text'. fktError(uMsg:str, bLoginRequired:bool[, bRateLimit:bool]) is called in the worker thread on errors """
        self.AddJob(fktJob=self._SendTextCommand, dKwArgs={'uText': uText, 'uDeviceName': uDeviceName, 'uDomain': uDomain, 'uLocale': uLocale, 'fktError': fktError})

    def _SendTextCommand(self, *, uText:str, uDeviceName:str, uDomain:str, uLocale:str, fktError:Callable) -> None:
        if '|' in uText:
            uDeviceName, uText = uText.split('|', 1)
        uDeviceName = uDeviceName.strip()
        uText       = uText.strip()
        if uText == '':
            Logger.warning('AlexaHelper: Empty text command, nothing sent')
            return
        try:
            oSession:requests.Session = self.EnsureSession(uDomain=uDomain, uLocale=uLocale)
            dDevice:Dict              = self.FindDevice(oSession=oSession, uDomain=uDomain, uDeviceName=uDeviceName)
            self.PostSequenceNode(oSession=oSession, uDomain=uDomain, uLocale=uLocale, dDevice=dDevice, uType='Alexa.TextCommand',
                                  dPayload={'skillId': 'amzn1.ask.1p.tellalexa', 'text': uText}, uInfo='text command ' + uText)
            Logger.debug(f'AlexaHelper: Text command sent to "{dDevice.get("accountName", "")}": {uText}')
        except cAlexaLoginRequired as e:
            fktError(str(e), True)
        except cAlexaRateLimit as e:
            fktError(str(e), False, True)
        except Exception as e:
            fktError(str(e), False)

    def PostSequenceNode(self, *, oSession:requests.Session, uDomain:str, uLocale:str, dDevice:Dict, uType:str, dPayload:Dict, uInfo:str) -> None:
        """ Sends one sequence command (eg Alexa.TextCommand, Alexa.Speak) to a device. Device, locale and customer id are added to the payload """
        dOperationPayload:Dict = {'deviceType':         dDevice['deviceType'],
                                  'deviceSerialNumber': dDevice['serialNumber'],
                                  'locale':             uLocale,
                                  'customerId':         self.GetCustomerId(oSession=oSession, uDomain=uDomain)}
        dOperationPayload.update(dPayload)
        dNode:Dict = {'@type':            'com.amazon.alexa.behaviors.model.OpaquePayloadOperationNode',
                      'type':             uType,
                      'operationPayload': dOperationPayload}
        dSequence:Dict = {'@type':     'com.amazon.alexa.behaviors.model.Sequence',
                          'startNode': {'@type': 'com.amazon.alexa.behaviors.model.SerialNode', 'nodesToExecute': [dNode]}}
        dBody:Dict = {'behaviorId': 'PREVIEW', 'sequenceJson': json.dumps(dSequence), 'status': 'ENABLED'}
        oResp:requests.Response = oSession.post(f'https://alexa.amazon.{uDomain}/api/behaviors/preview', timeout=fRequestTimeOut, json=dBody)
        # Amazon limits the number of sequence commands (HTTP 429): retry after a short wait (worker thread, the GUI does not wait)
        for fWait in aRateLimitRetryWaits:
            if oResp.status_code != 429:
                break
            Logger.warning(f'AlexaHelper: Amazon rate limit (HTTP 429), retry in {fWait:.0f} s')
            time.sleep(fWait)
            oResp = oSession.post(f'https://alexa.amazon.{uDomain}/api/behaviors/preview', timeout=fRequestTimeOut, json=dBody)
        if oResp.status_code == 429:
            raise cAlexaRateLimit('Amazon rate limit (HTTP 429), not sent: ' + uInfo)
        self.CheckResponse(oResp=oResp, uInfo=uInfo)

    def CheckResponse(self, *, oResp:requests.Response, uInfo:str) -> None:
        """ Raises an exception, if the request failed """
        if oResp.status_code in (401, 403):
            # cookies expired early: refresh once and retry next time
            self.fCookieTime = 0.0
        if oResp.status_code != 200:
            raise Exception(f'{uInfo} failed: HTTP {oResp.status_code} {oResp.text[:200]}')

    def SendApiCommand(self, *, uApi:str, dParams:Dict, uDeviceName:str, uDomain:str, uLocale:str, fktError:Callable) -> None:
        """ Queues an api command. uApi: np/command, sequence or dnd. dParams: the command (json), an optional key 'device' selects an other device.
        fktError(uMsg:str, bLoginRequired:bool[, bRateLimit:bool]) is called in the worker thread on errors """
        self.AddJob(fktJob=self._SendApiCommand, dKwArgs={'uApi': uApi, 'dParams': dParams, 'uDeviceName': uDeviceName, 'uDomain': uDomain, 'uLocale': uLocale, 'fktError': fktError})

    def _SendApiCommand(self, *, uApi:str, dParams:Dict, uDeviceName:str, uDomain:str, uLocale:str, fktError:Callable) -> None:
        dParams = dict(dParams)
        uDevice:str = str(dParams.pop('device', '')).strip()
        if uDevice != '':
            uDeviceName = uDevice
        uInfo:str = f'api command {uApi} {json.dumps(dParams, ensure_ascii=False)}'
        try:
            oSession:requests.Session = self.EnsureSession(uDomain=uDomain, uLocale=uLocale)
            dDevice:Dict              = self.FindDevice(oSession=oSession, uDomain=uDomain, uDeviceName=uDeviceName)
            dQuery:Dict               = {'deviceSerialNumber': dDevice['serialNumber'], 'deviceType': dDevice['deviceType']}
            oResp:requests.Response
            if uApi == 'np/command':
                oResp = oSession.post(f'https://alexa.amazon.{uDomain}/api/np/command', params=dQuery, json=dParams, timeout=fRequestTimeOut)
                self.CheckResponse(oResp=oResp, uInfo=uInfo)
            elif uApi == 'sequence':
                uType:str = str(dParams.pop('type', ''))
                if uType == '':
                    raise Exception(f'{uInfo}: the sequence command needs a type')
                self.PostSequenceNode(oSession=oSession, uDomain=uDomain, uLocale=uLocale, dDevice=dDevice, uType=uType, dPayload=dParams, uInfo=uInfo)
            elif uApi == 'dnd':
                dBody:Dict = dict(dQuery)
                dBody.update(dParams)
                oResp = oSession.put(f'https://alexa.amazon.{uDomain}/api/dnd/status', json=dBody, timeout=fRequestTimeOut)
                self.CheckResponse(oResp=oResp, uInfo=uInfo)
            else:
                raise Exception(f'unknown api: {uApi} (np/command, sequence or dnd)')
            Logger.debug(f'AlexaHelper: Api command sent to "{dDevice.get("accountName", "")}": {uApi} {json.dumps(dParams, ensure_ascii=False)}')
        except cAlexaLoginRequired as e:
            fktError(str(e), True)
        except cAlexaRateLimit as e:
            fktError(str(e), False, True)
        except Exception as e:
            fktError(str(e), False)

    def GetPlayerStatus(self, *, uDeviceName:str, uDomain:str, uLocale:str, fktResult:Callable, fktError:Callable) -> None:
        """ Queues the reading of the player status. fktResult(dStatus:Dict) is called in the worker thread with the keys
        state (PLAYING, PAUSED, BUFFERING or IDLE), title, artist, album, provider, volume (0-100, '' if unknown), muted (0/1) """
        self.AddJob(fktJob=self._GetPlayerStatus, dKwArgs={'uDeviceName': uDeviceName, 'uDomain': uDomain, 'uLocale': uLocale, 'fktResult': fktResult, 'fktError': fktError})

    def _GetPlayerStatus(self, *, uDeviceName:str, uDomain:str, uLocale:str, fktResult:Callable, fktError:Callable) -> None:
        try:
            oSession:requests.Session = self.EnsureSession(uDomain=uDomain, uLocale=uLocale)
            dDevice:Dict              = self.FindDevice(oSession=oSession, uDomain=uDomain, uDeviceName=uDeviceName.strip())
            dQuery:Dict               = {'deviceSerialNumber': dDevice['serialNumber'], 'deviceType': dDevice['deviceType'], 'screenWidth': 1440}
            oResp:requests.Response   = oSession.get(f'https://alexa.amazon.{uDomain}/api/np/player', params=dQuery, timeout=fRequestTimeOut)
            self.CheckResponse(oResp=oResp, uInfo='player status')
            fktResult(ParsePlayerStatus(oResp.json()))
        except cAlexaLoginRequired as e:
            fktError(str(e), True)
        except Exception as e:
            fktError(str(e), False)


oAlexaAccount:Optional[cAlexaAccount] = None


def GetAlexaAccount() -> cAlexaAccount:
    """ Returns the account singleton (one Amazon account per ORCA installation) """
    global oAlexaAccount
    if oAlexaAccount is None:
        oAlexaAccount = cAlexaAccount()
    return oAlexaAccount
