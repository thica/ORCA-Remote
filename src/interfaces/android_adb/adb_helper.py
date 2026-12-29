# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__  import annotations
from typing      import Dict
from typing      import List
from typing      import Optional

import base64
import os
import re
import socket
import struct
import threading
import time
from enum       import Enum
from enum       import auto
from functools  import partial

import rsa
from pyasn1.type            import univ
from pyasn1.codec.der       import encoder as oDerEncoder


from kivy.logger            import Logger
from kivy.clock             import Clock
from ORCA.utils.Path        import cPath
from ORCA.utils.platform    import OS_GetSystemUserPath
from ORCA.vars.Access       import GetVar
from ORCA.vars.Access       import SetVar
from ORCA.utils.Wildcard    import MatchWildCard

try:
    import adb_shell, adb_shell.adb_device as m
except Exception as e:
    print ("python ADBDIAG error:", repr(e))

from ORCA.Globals import Globals
from adb_shell.adb_device import AdbDevice
from adb_shell.adb_device import AdbDeviceTcp
from adb_shell.transport.tcp_transport import TcpTransport
from adb_shell.auth.sign_pythonrsa import PythonRSASigner

class eOS_Type(Enum):
    """
    Helper Class to abstract Android OS Types
    """

    eAndroid_Unknown    = auto()
    eAndroid_Vanilla    = auto()
    eAndroid_TV         = auto()
    eAndroid_Shield     = auto()
    eAndroid_FireTV     = auto()

def OSString2OSEnum(*,uOS_TYPE:str) -> eOS_Type:
    """
    Converts a OS String into an OS enum
    """

    match uOS_TYPE.lower():
        case 'android_vanilla':     return eOS_Type.eAndroid_Vanilla
        case 'android_shield':      return eOS_Type.eAndroid_Shield
        case 'android_tv':          return eOS_Type.eAndroid_TV
        case 'android_firetv':      return eOS_Type.eAndroid_FireTV
        case _:                     return eOS_Type.eAndroid_Unknown

# wait time for each read from the device, while an app is started (starting an app might take longer than the interface timeout)
fAppStartTimeOut:float = 10.0

# RSA key handling
# adb authenticates by RSA keys: The device sends a token, which is signed by the private key.
# If the device does not know the key, the public key is sent and the device asks the user to allow the connection.
# If no key is found (eg on a new installation), ORCA creates its own key pair (once, in the background, as this takes some seconds).
# The rsa / pyasn1 packages are used (both required by adb_shell), as the adb_shell keygen requires cryptography, which is not available on all platforms

oKeyGenLock:threading.Lock                   = threading.Lock()
oKeyGenThread:Optional[threading.Thread]     = None

def GetOrcaKeyFolder() -> cPath:
    """ Returns the folder of the own ORCA adb keys """
    return Globals.oPathGlobalSettingsInterfaces + 'android_adb'

def GetOrcaKeyPath() -> cPath:
    """ Returns the path to the own ORCA adb private key (the public key is the same file name + '.pub') """
    return GetOrcaKeyFolder() + 'adbkey'

def CreateAndroidPublicKey(*, oPrivateKey:rsa.PrivateKey) -> str:
    """ Creates the public key in the adb (Android) format (same as adb_shell.auth.keygen.encode_pubkey) """
    iKeyBits:int    = 2048
    iModulus:int    = oPrivateKey.n
    iR32:int        = 1 << 32
    iN0Inv:int      = (-pow(iModulus, -1, iR32)) % iR32
    iRR:int         = pow(1 << iKeyBits, 2, iModulus)
    byKey:bytes     = struct.pack('<LL', iKeyBits // 32, iN0Inv)
    byKey          += iModulus.to_bytes(iKeyBits // 8, 'little')
    byKey          += iRR.to_bytes(iKeyBits // 8, 'little')
    byKey          += struct.pack('<L', oPrivateKey.e)
    uHostName:str   = 'unknown'
    try:
        uHostName = socket.gethostname()
    except Exception:
        pass
    return base64.b64encode(byKey).decode('ascii') + ' ORCA@' + uHostName

def CreatePKCS8PrivateKey(*, oPrivateKey:rsa.PrivateKey) -> str:
    """ Returns the private key as PEM encoded PKCS#8 key (format used by adb, the rsa package only writes PKCS#1) """
    oAlgorithm:univ.Sequence = univ.Sequence()
    oAlgorithm.setComponentByPosition(0, univ.ObjectIdentifier('1.2.840.113549.1.1.1'))
    oAlgorithm.setComponentByPosition(1, univ.Null(''))
    oKeyInfo:univ.Sequence = univ.Sequence()
    oKeyInfo.setComponentByPosition(0, univ.Integer(0))
    oKeyInfo.setComponentByPosition(1, oAlgorithm)
    oKeyInfo.setComponentByPosition(2, univ.OctetString(oPrivateKey.save_pkcs1(format='DER')))
    return rsa.pem.save_pem(oDerEncoder.encode(oKeyInfo), 'PRIVATE KEY').decode('ascii')

def CreateKeyFiles() -> None:
    """ Creates the own ORCA key pair. Runs in a background thread """
    oPath:cPath = GetOrcaKeyPath()
    try:
        Logger.info('Creating RSA keys for adb at '+str(oPath))
        GetOrcaKeyFolder().Create()
        oPrivateKey:rsa.PrivateKey
        oPublicKey, oPrivateKey = rsa.newkeys(2048)
        uPublic:str  = CreateAndroidPublicKey(oPrivateKey=oPrivateKey)
        uPrivate:str = CreatePKCS8PrivateKey(oPrivateKey=oPrivateKey)
        # written to temporary files and renamed, so that never a half written key is loaded
        uFnPrivate:str = str(oPath)
        with open(uFnPrivate + '.pub.tmp', 'w', encoding='ascii') as oFile:
            oFile.write(uPublic)
        with open(uFnPrivate + '.tmp', 'w', encoding='ascii') as oFile:
            oFile.write(uPrivate)
        os.replace(uFnPrivate + '.pub.tmp', uFnPrivate + '.pub')
        os.replace(uFnPrivate + '.tmp', uFnPrivate)
        Logger.info('RSA keys for adb created at '+str(oPath))
    except Exception as e:
        Logger.error('Error creating RSA keys for adb at '+str(oPath)+' '+str(e))

def StartKeyGeneration() -> None:
    """ Starts the creation of the own key pair in the background (only once) """
    global oKeyGenThread
    with oKeyGenLock:
        if oKeyGenThread is None:
            oKeyGenThread = threading.Thread(target=CreateKeyFiles, name='ADBKeyGeneration', daemon=True)
            oKeyGenThread.start()

def RestartKeyGeneration() -> None:
    """ Starts the creation of the own key pair again (eg. the existing own key was invalid and has been renamed) """
    global oKeyGenThread
    WaitForKeyGeneration()
    with oKeyGenLock:
        oKeyGenThread = None
    StartKeyGeneration()

def RenameInvalidOrcaKey() -> None:
    """
    Renames an own key, which can't be loaded (private and public key file), so that a new own key can be created
    Keys are never deleted: the renamed files are kept for the user
    """
    uFnPrivate:str  = str(GetOrcaKeyPath())
    uTail:str       = '.invalid_' + time.strftime('%Y%m%d_%H%M%S')
    for uFn in (uFnPrivate, uFnPrivate + '.pub'):
        if os.path.exists(uFn):
            try:
                os.replace(uFn, uFn + uTail)
                Logger.warning(f'Adbhelper: Invalid own adb key file renamed to {uFn + uTail}')
            except Exception as e:
                Logger.error(f'Adbhelper: Unable to rename invalid own adb key file {uFn}: {str(e)}')

def WaitForKeyGeneration() -> None:
    """ Waits, until the key creation has finished (if started) """
    with oKeyGenLock:
        oThread:Optional[threading.Thread] = oKeyGenThread
    if oThread is not None:
        oThread.join()

def LoadKey(*, oPath:cPath) -> PythonRSASigner:
    """
    Loads a private key and the public key (private key file name + '.pub')
    If there is no public key file, the public key is created from the private key.
    The public key is required: it is sent to the device, if the device does not know the key, to ask the user to allow the connection
    """
    uPublic:str = ''
    uFnPublic:str = str(oPath) + '.pub'
    with open(str(oPath)) as oFile:
        uPrivate:str = oFile.read()
    oSigner:PythonRSASigner = PythonRSASigner('', uPrivate)
    if os.path.exists(uFnPublic):
        with open(uFnPublic) as oFile:
            uPublic = oFile.read().strip()
    if uPublic == '':
        uPublic = CreateAndroidPublicKey(oPrivateKey=oSigner.priv_key)
    oSigner.pub_key = uPublic
    return oSigner

# User confirmation
# If the device does not know the key, it asks the user to allow the connection.
# Then the user is asked by ORCA as well (notification "on_userconfirmation_request", handled by app_WaitForUserConfirmation in the standard actions).
# Android shows the dialog only for the first connection, which sends the public key, and dismisses it, if this connection is closed. So:
# * the first connection is aborted before it sends the public key (OnAuthRequested) and closed, then the background thread opens the waiting connection
# * while waiting, Connect does not open any connection
# The waiting connection has a very long wait time, as the user might need some time (eg. the TV is still booting).
# The status var is set to
# * CONFIRMED by the thread (in the main thread), if the user confirmed on the device
# * CANCELLED by ORCA, if the user cancelled in ORCA: then the waiting connection is closed, which dismisses the dialog on the device as well
# * CANCELLED by the thread, if the device closed the waiting connection itself (eg. the user denied on the device, or the device restarted)

fUserConfirmationWaitTime:float     = 3600.0    # wait time of the waiting connection, it is opened again after this time
fUserConfirmationReadTimeOut:float  = 2.0       # read timeout for the packets of the waiting connection (not for the wait for the confirmation), also the time to detect a closed connection
fUserConfirmationCheckInterval:float = 0.5      # interval to check, if ORCA cancelled the confirmation

oWaitingLock:threading.Lock             = threading.Lock()
dWaitingTransports:Dict[str,TcpTransport] = {}

class cUserConfirmationPending(Exception):
    """ Raised by Connect, if the connection waits for the user confirmation on the device """
    pass

class cAuthState:
    """ Remembers, if a connection reached the point, where the device asks the user to allow the connection """
    def __init__(self) -> None:
        self.bAuthRequested:bool = False

    # noinspection PyUnusedLocal
    def OnAuthRequested(self, oAdbIOManager) -> None:
        """ auth_callback of adb_shell """
        self.bAuthRequested = True

def GetUserConfirmationStatusVarName(*, uConfigName:str) -> str:
    """ Returns the name of the status var for the user confirmation """
    return 'ANDROID_ADB_USERCONFIRM_' + uConfigName

def SetUserConfirmationStatus(uStatusVar:str, uStatus:str, *largs) -> None:
    """ Sets the status var (called by the Clock in the main thread) """
    if GetVar(uVarName=uStatusVar) == 'WAITING':
        SetVar(uVarName=uStatusVar, oVarValue=uStatus)

def StopWaitingConnection(*, uStatusVar:str) -> None:
    """
    Closes the waiting connection of the background thread (if any)
    Only the socket is closed: adb_shell holds a lock during connect, so AdbDevice.close() would block until the connect returns
    """
    with oWaitingLock:
        oTransport:Optional[TcpTransport] = dWaitingTransports.pop(uStatusVar, None)
    if oTransport is not None:
        try:
            oTransport.close()
        except Exception:
            pass

def CheckUserConfirmationEnd(uStatusVar:str, *largs) -> bool:
    """ Clock (main thread): once the confirmation is no longer waiting (eg. cancelled in ORCA), the waiting connection is closed. Returns False to stop the check """
    if GetVar(uVarName=uStatusVar) == 'WAITING':
        return True
    StopWaitingConnection(uStatusVar=uStatusVar)
    return False

def WaitForUserConfirmation(*, uHost:str, uPort:str, fTimeOut:float, aRSA_KEYS:List, uStatusVar:str) -> None:
    """
    Keeps exactly one connection open, which waits for the confirmation on the device. Runs in a background thread, until the user confirmed or cancelled
    If the device does not get a confirmation within the wait time (or is not reachable), the connection is opened again
    """
    while GetVar(uVarName=uStatusVar) == 'WAITING':
        oTransport:TcpTransport = TcpTransport(uHost, int(uPort))
        oDevice:AdbDevice       = AdbDevice(oTransport, default_transport_timeout_s=fTimeOut)
        oAuthState:cAuthState   = cAuthState()
        with oWaitingLock:
            dWaitingTransports[uStatusVar] = oTransport
        fStart:float = time.monotonic()
        try:
            Logger.debug(f'Adbhelper: Waiting for the user confirmation on {uHost}:{uPort}')
            oDevice.connect(rsa_keys=aRSA_KEYS, auth_timeout_s=fUserConfirmationWaitTime, read_timeout_s=fUserConfirmationReadTimeOut, auth_callback=oAuthState.OnAuthRequested)
            Logger.info(f'Adbhelper: User confirmed the connection on {uHost}:{uPort}')
            Clock.schedule_once(partial(SetUserConfirmationStatus, uStatusVar, 'CONFIRMED'))
            break
        except Exception as e:
            if GetVar(uVarName=uStatusVar) != 'WAITING':
                Logger.debug(f'Adbhelper: Waiting connection closed on {uHost}:{uPort}, as the confirmation is no longer waiting')
                break
            fElapsed:float = time.monotonic() - fStart
            if oAuthState.bAuthRequested and fElapsed < fUserConfirmationWaitTime - 1.0:
                Logger.info(f'Adbhelper: Device {uHost}:{uPort} ended the wait for the user confirmation after {fElapsed:.1f} s (denied on the device or device restarted): {str(e)}')
                Clock.schedule_once(partial(SetUserConfirmationStatus, uStatusVar, 'CANCELLED'))
                break
            Logger.debug(f'Adbhelper: No user confirmation yet on {uHost}:{uPort}: {str(e)}')
            # prevents a busy loop, if the device is not reachable
            time.sleep(1.0)
        finally:
            with oWaitingLock:
                if dWaitingTransports.get(uStatusVar) is oTransport:
                    del dWaitingTransports[uStatusVar]
            try:
                oTransport.close()
            except Exception:
                pass
    Logger.debug(f'Adbhelper: Stopped waiting for the user confirmation on {uHost}:{uPort}')

# noinspection PyUnusedLocal
class cADB_Helper:

    def __init__(self):
        self.aGlobalRSA_KEYS:List               = []
        self.bOrcaKeyLoaded:bool                = False
        self.bAuthRequested:bool                = False
        self.oDevice:Optional[AdbDeviceTcp]     = None
        self.uHost:str                          = ''
        self.aAppList: List[str]                = []
        self.eAndroidType:eOS_Type              = eOS_Type.eAndroid_Vanilla
        #supported:
        # android_tv
        # android_vanilla
        # android_shield
        # android_firetv
        self.Load_RSA_KEYS()

    def Connect(self,uHost:str, uPort:str ,fTimeOut:float, uInterFaceName:str='', uConfigName:str='') -> cADB_Helper:
        """
        Connects to the device. If the device asks the user to allow the connection, the user is asked by ORCA as well (see RequestUserConfirmation)
        The connect fails in this case (cUserConfirmationPending), the next connect after the confirmation will work
        While waiting for the confirmation, no connection is opened (it would dismiss the dialog on the device)
        """
        self.uHost   = uHost
        if self.IsWaitingForUserConfirmation(uConfigName=uConfigName):
            raise cUserConfirmationPending(f'Waiting for the user confirmation on {uHost}:{uPort}')
        if not self.bOrcaKeyLoaded:
            # the own key did not exist on init: wait for it, as it is created in the background
            WaitForKeyGeneration()
            self.Load_RSA_KEYS()
        self.bAuthRequested = False
        self.oDevice = AdbDeviceTcp(uHost, int(uPort), default_transport_timeout_s=fTimeOut)
        try:
            self.oDevice.connect(rsa_keys=self.aGlobalRSA_KEYS, auth_timeout_s=fTimeOut, auth_callback=self.OnAuthRequested)
        except Exception:
            if self.bAuthRequested:
                # the first connection (aborted before sending the public key) is closed, before the background thread opens the waiting connection
                try:
                    self.oDevice.close()
                except Exception:
                    pass
                self.RequestUserConfirmation(uPort=uPort, fTimeOut=fTimeOut, uInterFaceName=uInterFaceName, uConfigName=uConfigName)
                raise cUserConfirmationPending(f'Waiting for the user confirmation on {uHost}:{uPort}') from None
            raise
        return self

    # noinspection PyMethodMayBeStatic
    def IsWaitingForUserConfirmation(self, *, uConfigName:str) -> bool:
        """ Returns, if the connection waits for the user confirmation on the device """
        return GetVar(uVarName=GetUserConfirmationStatusVarName(uConfigName=uConfigName)) == 'WAITING'

    # noinspection PyMethodMayBeStatic
    def ConsumeUserCancel(self, *, uConfigName:str) -> bool:
        """ Returns, if the user cancelled the confirmation. The cancel is reset, so that the user is asked again on a later connect """
        uStatusVar:str = GetUserConfirmationStatusVarName(uConfigName=uConfigName)
        if GetVar(uVarName=uStatusVar) == 'CANCELLED':
            SetVar(uVarName=uStatusVar, oVarValue='')
            return True
        return False

    # noinspection PyUnusedLocal
    def OnAuthRequested(self, oAdbIOManager) -> None:
        """
        Called by adb_shell, if the device does not know the key, just before the public key would be sent
        The connection is aborted here, before the public key is sent: the device must get the public key first in the waiting connection of the background thread.
        Android shows no dialog, if the first connection, which sent the public key, is closed and the key is sent again (tested on a NVidia Shield)
        """
        Logger.info(f'Adbhelper: Device {self.uHost} asks the user to allow the connection')
        self.bAuthRequested = True
        raise cUserConfirmationPending(f'Device {self.uHost} asks the user to allow the connection')

    def RequestUserConfirmation(self, *, uPort:str, fTimeOut:float, uInterFaceName:str, uConfigName:str) -> None:
        """ Asks the user to allow the connection on the device and waits in the background for the confirmation (only once, while waiting) """
        uStatusVar:str = GetUserConfirmationStatusVarName(uConfigName=uConfigName)
        if GetVar(uVarName=uStatusVar) == 'WAITING':
            return
        SetVar(uVarName=uStatusVar, oVarValue='WAITING')
        oThread:threading.Thread = threading.Thread(target=WaitForUserConfirmation, name='ADBUserConfirmation', daemon=True,
                                                    kwargs={'uHost':self.uHost, 'uPort':uPort, 'fTimeOut':fTimeOut, 'aRSA_KEYS':list(self.aGlobalRSA_KEYS), 'uStatusVar':uStatusVar})
        oThread.start()
        # closes the waiting connection, if ORCA cancels the confirmation (dismisses the dialog on the device as well)
        Clock.schedule_interval(partial(CheckUserConfirmationEnd, uStatusVar), fUserConfirmationCheckInterval)
        Globals.oNotifications.SendNotification(uNotification='on_userconfirmation_request',
                                                title='$lvar(IFACE_ANDROID_ADB_1): ' + self.uHost,
                                                message='$lvar(IFACE_ANDROID_ADB_2)',
                                                statusvar=uStatusVar,
                                                interfacename=uInterFaceName,
                                                configname=uConfigName)
    def Load_RSA_KEYS(self) -> None:
        # The own ORCA key first: adb_shell tries to sign with all keys, but offers only the public key of the first key to the device.
        # So an already authorized key (eg from an adb installation) still works, and an unknown device is asked to allow the ORCA key.
        # A key of an adb installation might not be authorized on the device (or invalid), so it can't be the first one
        oOrcaKeyPath:cPath = GetOrcaKeyPath()
        aKeyPathes:List[cPath] = [oOrcaKeyPath,
                                  cPath(OS_GetSystemUserPath() + '.android/adbkey'),
                                  Globals.oPathUserDownload+"/adbkey",
                                  Globals.oPathTmp+"/adbkey"]

        self.aGlobalRSA_KEYS.clear()
        self.bOrcaKeyLoaded = False
        for oPath in aKeyPathes:
            if oPath.Exists():
                try:
                    self.aGlobalRSA_KEYS.append(LoadKey(oPath=oPath))
                    Logger.info('RSA Keyfiles loaded from '+str(oPath))
                    if oPath is oOrcaKeyPath:
                        self.bOrcaKeyLoaded = True
                except Exception as e:
                    Logger.error('Error Loading RSA Keys from '+str(oPath)+' '+str(e))
                    if oPath is oOrcaKeyPath:
                        # an invalid own key is renamed (not deleted) and a new one is created
                        RenameInvalidOrcaKey()
                        if not oOrcaKeyPath.Exists():
                            RestartKeyGeneration()
            else:
                Logger.debug('No RSA Keyfiles at '+str(oPath))

        # the own key is always created, even if other keys exist (they might not be authorized on the device)
        if not oOrcaKeyPath.Exists():
            StartKeyGeneration()

    # noinspection PyUnusedLocal
    def Shell(self, uCommand:str, fTimeOut:float=1.0, fTransportTimeOut:Optional[float]=None) -> str:
        """
        Run command on the device, returning the output.
        fTransportTimeOut: wait time for each read from the device, if not given the default of the connection (interface timeout) is used
        A read timeout leaves the connection in an unusable state, so slow commands (eg. starting an app) need a longer wait time
        """
        if fTransportTimeOut is None:
            return self.oDevice.shell(uCommand)
        return self.oDevice.shell(uCommand, transport_timeout_s=fTransportTimeOut)

    def _GetAppList(self, fTimeOut:float=1.0) -> None:
        aAppList:List[str] = []
        self.aAppList.clear()
        if len(self.aAppList)==0:
            uAppList = self.Shell(uCommand="pm list packages -f", fTimeOut=fTimeOut)
            aAppList = uAppList.split('\n')
            for uLine in aAppList:
                uLine=uLine.lower().replace("package:", "")
                self.aAppList.append(uLine)
                if "google.android.tv.settings" in uLine and self.eAndroidType==eOS_Type.eAndroid_Vanilla:
                    self.eAndroidType=eOS_Type.eAndroid_TV
                if "com.nvidia.bluetooth.shieldbluetoothmanager" in uLine:
                    self.eAndroidType = eOS_Type.eAndroid_Shield
                if "com.amazon.tv.launcher" in uLine:
                    self.eAndroidType = eOS_Type.eAndroid_FireTV

    def _GetAppName(self, uAppName, fTimeOut:float=1.0) -> str:

        """
            Gets an APK Appname, to a given Appname
        :param uAppName: The name of the App to search for; Could be either a single app string (eg "kodi" (without double quotes)), or a comma separated list. In best case, all the strings to search for included in brackect. Supports Wildcards!
        :param fTimeOut: Dummy here
        :return: The found app name, or empty string if not found
        Example: xxx._GetApppName("[*amazonmusic*],[*amazon.music*],[*amazon?music*]",2)
        """

        uRet: str = ''
        uPackageName:str
        uLineAppName:str
        uLinePackageName:str
        iOSTYPE:int

        self._GetAppList(fTimeOut)
        aAppNames:List[str] = []
        aAppNamesTmp:List[str] = []

        try:
            aAppNamesTmp = uAppName.split(',')
            for uLineAppName in aAppNamesTmp:
                if not uLineAppName.startswith("am ") and not uLineAppName.startswith("[am "):
                    aAppNames.append(uLineAppName.replace("[", "").replace("]", "").lower())
                else:
                    aAppNames.append(uLineAppName.replace("[", "").replace("]", ""))

            for uLinePackageName in self.aAppList:
                for uLineAppName in aAppNames:
                    if MatchWildCard(uMatchWithWildCard=uLineAppName,uValue=uLinePackageName):
                        return uLinePackageName.split("=")[-1]
                    else:
                        if "--->" in uLineAppName:

                            iAndroid_Type = OSString2OSEnum(uOS_TYPE=uLineAppName.split("--->")[1])
                            uLineAppName=uLineAppName.split("--->")[0]
                            if iAndroid_Type==self.eAndroidType:
                                if not uLineAppName.startswith("am"):
                                    return uLineAppName.split("=")[-1]
                                else:
                                    return uLineAppName
        except Exception:
            Logger.debug (msg=f"Exception in _GetAppName: {uAppName}")
        return ""

    def StartApp(self, uCommand:str, fTimeOut:float=1.0) -> str:
        uAppName:str=self._GetAppName(uCommand,fTimeOut)
        if uAppName:
            if not uAppName.startswith("am"):
                tt=self.Shell(uCommand=f"monkey -p {uAppName} -c android.intent.category.LAUNCHER 1", fTimeOut=fTimeOut, fTransportTimeOut=fAppStartTimeOut)
            else:
                tt=self.Shell(uCommand=uAppName, fTimeOut=fTimeOut, fTransportTimeOut=fAppStartTimeOut)
        else:
            Logger.error(f"App not found: {uCommand}")
        return ""

    def GetAppList(self, uCommand:str, fTimeOut:float=1.0) -> str:
        """fetches the list of all installed apps from an Android device
           The result will be saved for later calls
         """
        uAppList: str = GetVar('ADB_APPLIST_' + self.uHost)
        if uAppList=='':
            uAppList = self.Shell(uCommand=uCommand, fTimeOut=fTimeOut)
            Logger.debug('GetAppList:'+str(uAppList))
            SetVar('ADB_APPLIST_' + self.uHost, uAppList)
        return uAppList

    def GetAppName(self, uCommand:str, fTimeOut:float=1.0) -> str:
        """
        Returns the package name to a given app name
        The app name is usually a list of wildcard patterns (eg. "[*org.xbmc.kodi*],[*kodi*]"), searched like in StartApp
        If no pattern matches, the app name is used as a regular expression on the stored app list (old format)
        """
        uAppName:str = self._GetAppName(uCommand,fTimeOut)
        if uAppName:
            return uAppName
        uAppList:str=GetVar('ADB_APPLIST_'+self.uHost)
        return self.FindPackageName(uAppName=uCommand,uAppList=uAppList)

    # noinspection PyMethodMayBeStatic
    def GetAppIntent(self, uCommand:str, fTimeOut:float=1.0) ->str:

        uAppName:str
        uAppDump:str
        uIntent:str = ''
        uSearch:str
        uAppName,uAppDump = uCommand.split('|||')
        uSearch = uAppName+"/."
        aDumpLines:List[str] = uAppDump.splitlines()

        aKnownIntents:List[str] =["Command"]

        for uLine in aDumpLines:
            if uSearch in uLine:
                uIntent = uLine
            if 'android.intent.category.LAUNCHER' in uLine or 'android.intent.category.LEANBACK_LAUNCHER' in uLine:
                break
        if uIntent:
            uIntent = uIntent.strip().split(' ')[1]
        else:
            uSearch = uAppName
            for uLine in aDumpLines:
                if uSearch in uLine:
                    uIntent = uLine
                    break
                if 'android.intent.category.LAUNCHER' in uLine or 'android.intent.category.LEANBACK_LAUNCHER' in uLine:
                    break
            if uIntent:
                if 'cmp=' in uIntent:
                    uIntent = uIntent.strip().split('cmp=')[1]
                    uIntent = uIntent[:-1]
                    # something hacky until we identify why this is wrong identified from the dump
                    uIntent=uIntent.replace('.nvidia','')
                else:
                    uIntent = uIntent.strip().split(' ')[1]
        return uIntent

    def Close(self) -> None:
        try:
            if self.oDevice is not None:
                self.oDevice.close()
        except Exception as e:
            Logger.debug(f'Adbhelper: Failure on close: {str(e)}`')
            pass

    # noinspection PyMethodMayBeStatic
    def FindPackageName(self,*,uAppList:str,uAppName:str) -> str:

        """  ^(?=.*amazon)(?=.*music).*$ """

        uPackageName:str = uAppName

        try:
            oResult=re.compile(uAppName,re.MULTILINE).search(uAppList)
            if oResult:
                # noinspection PyUnresolvedReferences
                uResult=uAppList[oResult.regs[0][0]:oResult.regs[0][1]]
                uPackageName = uResult.split('=')[-1]
        except Exception as e:
            Logger.info('FindPackageName: couldn\'t validate Appname as regex, returning the default value: %s (%s)' % (uAppName,str(e)))
        return uPackageName

