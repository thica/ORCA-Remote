# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import annotations
from typing import Union

import os
import logging

from os                     import remove
from os                     import rename
from shutil                 import copyfile

from copy import copy
from kivy.logger            import Logger
from ORCA.utils.LogError    import LogError
from ORCA.vars.Replace      import ReplaceVars
from ORCA.utils.Path        import cPath
from ORCA.utils.Path        import CleanUp
from ORCA.utils.typeconvert import ToUnicode
from os.path                import basename
from os.path                import isfile
from ORCA.utils.Path        import AdjustPathToUnix

uSeparator = os.sep

__all__ = ['cFileName']


class cFileName:
    def __init__(self,uFile: Union[str,cPath,cFileName] = ''):

        self.oPath: cPath  = cPath()
        self.uRaw: str = ''
        if isinstance(uFile, str):
            self.uRaw = uFile
            if uFile:
                for uChar in '/\\:':
                    if uChar in self.uRaw:
                        self.ImportFullPath(uFnFullName=uFile)
                        break

        elif isinstance(uFile, cPath):
            self.oPath  = uFile
            self.uRaw   = ''
        elif isinstance(uFile, cFileName):
            self.oPath  = uFile.oPath
            self.uRaw = uFile.uRaw
        else:
            LogError(uMsg=f'cFileName, illegal constructor: {type(uFile)}')
        self.uFinal: str      = ''
        self.bDirty: bool     = True

    def __str__(self) ->str:
        if not self.bDirty:
            return self.uFinal
        else:
            self._CreateFinal()
            return self.uFinal

    def __add__(self, vFile: Union[str,cFileName]) ->cFileName:
        if isinstance(vFile, str):
            oRet: cFileName = copy(self)
            oRet.uRaw    += vFile
            oRet.bDirty  = True

            if Logger.level ==logging.DEBUG:
                for uChar in '/\\:':
                    if uChar in vFile:
                        LogError(uMsg='do not pass full strings to a filename (use import)', bTrackStack=True)

            return oRet
        elif isinstance(vFile, cFileName):
            oRet: cFileName = copy(self)
            oRet.uRaw+=vFile.uRaw
            oRet.bDirty = True
            return oRet
        else:
            LogError(uMsg=f'cFileName, illegal add: {str(type(vFile))}')
        return self

    def __radd__(self, uOther: str) ->str:
        if isinstance(uOther, str):
            return uOther+str(self)
        else:
            return uOther

    @property
    def basename(self) ->str:
        return self.uRaw

    @property
    def extension(self) ->str:
        try:
            uBaseName:str   = self.basename
            iPos:int        = uBaseName.rfind('.')
            if iPos>0:
                return uBaseName[iPos+1:]
            else:
                return ''
        except Exception:
            Logger.error(f'Unable to get extension of {uBaseName}')
            return ''

    @property
    def basename_without_extension(self) ->str:
        try:
            uBaseName: str = self.basename
            uExtension: str = self.extension
            if not uExtension:
                return uBaseName
            return uBaseName[:len(uBaseName)-len(uExtension)-1]
        except Exception:
            Logger.error(f'Unable to get basename without extension of {uBaseName}')
            return uBaseName


    @property
    def string(self) ->str:
        if not self.bDirty:
            return self.uFinal
        else:
            self._CreateFinal()
            return self.uFinal

    @property
    def unixstring(self) ->str:
        return AdjustPathToUnix(uPath=str(self))

    @property
    def urlstring(self) ->str:
        return AdjustPathToUnix(uPath=str(self)).replace(':/', '://')

    def _CreateFinal(self) ->None:
        self.bDirty = False
        if self.uRaw:
            self.uFinal = CleanUp(uFinal=ReplaceVars(self.oPath.uRaw)+ ReplaceVars(self.uRaw))
        else:
            self.uFinal=''

    def Clear(self) ->cFileName:
        self.oPath.uRaw = ''
        self.uRaw       = ''
        self.bDirty     = True
        return self

    def Exists(self) ->bool:
        """
        Checks, if a file exists
        :return: Returns True if the the given filename exists
        """
        return isfile(str(self))


    def Copy(self,*,oNewFile: Union[cFileName,cPath]) ->bool:
        """
        Copies a file

        :param cFileName/cPath oNewFile: Destination file name or destination path
        :return: True, if successful
        """

        try:
            if isinstance(oNewFile,cFileName):
                copyfile(str(self),str(oNewFile))
            else:
                oNewFileTmp=cFileName(oNewFile)+self.basename
                copyfile(str(self), str(oNewFileTmp))
            return True
        except Exception as e:
            LogError (uMsg=f'can\'t copy file [{self}] to [{oNewFile}]', oException=e)
            return False

    def ImportFullPath(self,*,uFnFullName: str) ->cFileName:
        if uFnFullName.startswith('$var('):
            if uFnFullName.endswith(')'):
                if '/' not in uFnFullName and '\\' not in uFnFullName:
                    Logger.warning(f'Variable on FileName needs to replaced on import, is this what you want?: {uFnFullName}')
                    uFnFullName = ReplaceVars(uFnFullName)

        self.oPath.ImportFullPath(uFnFullName=uFnFullName)
        self.uRaw=basename(uFnFullName)
        self.bDirty = True
        return self

    def Delete(self) ->bool:
        """
        Deletes a files
        :return: True, if successful
        """

        try:
            remove(str(self))
            return True
        except Exception as e:
            if self.Exists():
                uMsg= f'can\'t delete file {ToUnicode(e)}:{self}'
                Logger.warning (uMsg)
            return False

    def Rename(self,*,oNewFileName: cFileName) ->bool:
        """
        Renames a File

        :param cFileName oNewFileName: New file name
        :return: True, if successful
        """

        try:
            if self.Exists():
                if not oNewFileName.Exists():
                    rename(str(self),str(oNewFileName))
                    return True
            return False
        except Exception as e:
            LogError (uMsg=f'can\'t rename file [{self}] to [{oNewFileName}]', oException=e)
            return False

    def IsEmpty(self) ->bool:
        """
        Returns, if the FileName object is empty
        :return: True / False
        """
        return self.uRaw==''

    def Size(self) ->int:
        """
        Returns the size of a file
        :return: File size of -1 on error
        """

        try:
            return os.path.getsize(str(self))
        except Exception as e:
            LogError (uMsg=f'can\'t get filesize [{self}]', oException=e)
            return -1


    def Extension(self) -> str:
        """
        Returns the extension of a file (with dot)
        :return: extension as str
        """

        try:
            return os.path.splitext(str(self))[1]
        except Exception as e:
            LogError (uMsg=f'can\'t get file extension [{self}]', oException=e)
            return ""

    def Load(self):
        """ returns a content of file as string (unicode on Py3)
        :rtype: string
        :return: The File Content as string
        """

        try:
            f = None
            try:
                #should work for all xml files
                #f= codecs.open(str(self), 'r', encoding='utf-8')
                f = open(str(self), 'r', encoding='utf-8', newline='')
                read_data = f.read()
            except Exception:
                if f is not None:
                    f.close()
                # should work for common other files
                try:
                    f = open(str(self), 'r', encoding='latin1', newline='')
                    read_data = f.read()
                except Exception:
                    #fallback
                    if f is not None:
                        f.close()
                    f = open(str(self), 'r', encoding='utf-8', errors='ignore', newline='')
                    read_data = f.read()
            f.close()
            return read_data
        except Exception as e:
            uMsg= f'can\'t load file [{self}] : {e}  '
            Logger.error (uMsg)
            return ''

    def Create(self):
        """
        Creates a file: not truncating it, not opening it
        :rtype: bool
        :return: True / False
        """
        try:
            f= open(str(self), 'a')
            f.close()
        except Exception as e:
            uMsg= f'can\'t create file [{self}] : {e}  '
            Logger.error (uMsg)
            return False
        return True
