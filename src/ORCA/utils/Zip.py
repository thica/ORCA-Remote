# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Union
from typing import List

from fnmatch                import fnmatch
from os                     import walk
from os.path                import basename
from os.path                import join
from os.path                import split
from zipfile                import ZIP_DEFLATED
from zipfile                import ZipFile
from zipfile                import is_zipfile

from kivy.logger            import Logger

from ORCA.utils.FileName    import cFileName
from ORCA.utils.Filesystem  import IsArchiveNameSafe
from ORCA.utils.Filesystem  import IsInsideFolder
from ORCA.utils.LogError    import LogError
from ORCA.utils.Path        import cPath
from ORCA.utils.typeconvert import ToUnicode

__all__ = ['cZipFile','cZipPath']

class cZipFile(cFileName):
    def IsZipFile(self)-> bool:
        """
        Checks if a file is a zipfile
        :return: True  is file is a zipfile
        """

        try:
            return is_zipfile(str(self))
        except Exception as e:
            LogError(uMsg=f'IsZipFile: Error for: {self}', oException=e)
            return False

    def ZipFile(self, oZipDest:cFileName, uRemovePath:str='') -> bool:
        """
        Zips a single file to a zip file

        :param cFileName oZipDest: Destination zip file
        :param string uRemovePath: Removes a specific folder part from the the zip file
        :return: True is succesfull
        """

        try:
            with ZipFile(str(oZipDest), 'w', ZIP_DEFLATED) as oZipFile:
                if uRemovePath == '':
                    oZipFile.write(str(self))
                else:
                    uArc:str = str(self)[len(uRemovePath):]
                    oZipFile.write(str(self), uArc)
            return True
        except Exception as e:
            Logger.critical(f'Zip: Fatal Error Zipping File: {ToUnicode(e)}')
            # do not leave an incomplete zip file
            oZipDest.Delete()
            return False

    def Unzip(self, oPath:cPath) -> bool:
        """
        Unzips a zip file  to a path
        If the output location does not yet exist, it creates it

        :param cPath oPath:
        :return: True if successful
        """

        uEach:str
        uEachNorm:str
        uRoot:str
        uName:str
        uFn:str
        oFn:Union[cFileName,None] = None
        oFolder:cPath

        try:

            Logger.debug(f'Extracting file [{self}] to path [{oPath}]')

            with ZipFile(str(self), 'r') as oZip:
                if not oPath.IsDir():
                    oPath.Create()
                for uEach in oZip.namelist():
                    oFn = None
                    # zip names always use slashes, but some tools store backslashes
                    uEachNorm = uEach.replace('\\', '/')

                    Logger.debug(f'Extracting {ToUnicode(basename(uEachNorm))}  ...')
                    # Check to see if the item was written to the zip file with an
                    # archive name that includes a parent directory. If it does, create
                    # the parent folder in the output workspace and then write the file,
                    # otherwise, just write the file to the workspace.
                    #
                    if not uEachNorm.endswith('/'):
                        uRoot, uName = split(uEachNorm)
                        oFolder = cPath(oPath) + uRoot
                        uFn = str(cFileName(oFolder) + uName)
                        # never write outside of the target folder (eg names with '../' or absolute names in a manipulated zip)
                        if not IsArchiveNameSafe(uName=uEachNorm) or not IsInsideFolder(uFolder=str(oPath), uFile=uFn):
                            Logger.warning(f'Unzip: Skipping file outside of the target folder: [{uEach}] in [{self}]')
                            continue
                        if not oFolder.IsDir():
                            oFolder.Create()
                        oFn = cFileName(oFolder) + uName
                        Logger.debug(f'... Writing to {uFn}')
                        with open(uFn, 'wb') as oFile:
                            oFile.write(oZip.read(uEach))
            return True
        except Exception as e:
            LogError(uMsg='Unzip: Fatal Error unzipping file',oException=e)
            # do not leave an incomplete file
            if oFn is not None:
                oFn.Delete()
            return False


class cZipPath(cPath):
    # noinspection PyDefaultArgument
    def ZipFolder(self, oFnZipDest:cFileName, uRemovePath:str='', aSkipFiles:List[str]=[])-> bool:
        """
        Zips a folder to a zip file

        :param cFileName oFnZipDest: Destination zip file
        :param string uRemovePath: Removes a specific folder part from the the zip files
        :param list aSkipFiles: List of files to exclude from the zip files
        :return: True is succesfull
        """

        uRoot:str

        try:
            Logger.debug(f'Zipping path [{self}] to file [{oFnZipDest}] , removing path [{uRemovePath}]')
            # no compression by purpose: zipping with compression is very slow on Android
            with ZipFile(str(oFnZipDest), 'w') as oZipFile:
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
                                oZipFile.write(uFile)
                            else:
                                uArc:str = uFile[len(uRemovePath):]
                                oZipFile.write(uFile, uArc)
                        else:
                            Logger.debug(f'Skip Zipping File [{uFile}]')

            return True
        except Exception as e:
            uMsg = 'Zip: Fatal Error Zipping Directory:' + ToUnicode(e)
            Logger.critical(uMsg)
            # do not leave an incomplete zip file
            oFnZipDest.Delete()
            return False
