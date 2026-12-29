# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                         import Dict
from typing                         import Any

from xml.etree.ElementTree          import Element
from kivy.logger                    import Logger
from ORCA.ui.ShowErrorPopUp         import ShowErrorPopUp
from ORCA.utils.FileName            import cFileName
from ORCA.utils.LogError            import LogError
from ORCA.utils.XML                 import GetXMLTextAttribute
from ORCA.utils.XML                 import GetXMLTextValue
from ORCA.utils.XML                 import LoadXMLFile
from ORCA.utils.Atlas               import CreateAtlas
from ORCA.utils.Path                import cPath
from ORCA.vars.Replace              import ReplaceVars
from ORCA.vars.Access               import SetVar
from ORCA.widgets.helper.HexColor   import GetColorFromHex

from ORCA.Globals import Globals

__all__ = ['cSkin']

class cSkin:
    """ Represents the Skin """
    def __init__(self):
        self.dSkinAttributes:Dict[str,Any]            = {}
        self.dSkinPics:Dict[str,cFileName]            = {}
        self.dSkinRedirects:Dict[str,cFileName]       = {}

    def LoadSkinDescription(self):
        """ Loads the a skin description """
        #AddGlobalVars:we do it here again: Todo: check if it either can be split or out somewhere else

        oET_Root:Element
        oXMLPics:Element
        oXMLColors:Element
        oXMLAtts:Element
        oXMLRedirects:Element
        oXMLAtt:Element
        uPicName:str
        uColorName:str
        uColor:str
        uAttName:str
        uAtt:str

        Globals.oTheScreen.AddGlobalVars()

        try:
            oET_Root = LoadXMLFile(oFile=Globals.oFnSkinXml)
            if oET_Root is not None:
                Logger.debug ('TheScreen: Loading Skin Description (pics)')
                oXMLPics = oET_Root.find('pics')
                if oXMLPics is not None:
                    for oXMLPic in oXMLPics.findall('pic'):
                        uPicName = GetXMLTextAttribute(oXMLNode=oXMLPic,uTag='name',bMandatory=False, vDefault='')
                        self.dSkinPics[uPicName]= cFileName(GetXMLTextAttribute(oXMLNode=oXMLPic,uTag='file',bMandatory=False,vDefault=''))

                Logger.debug ('TheScreen: Loading Skin Description (colors)')
                oXMLColors = oET_Root.find('colors')
                if oXMLColors is not None:
                    for oXMLColor in oXMLColors.findall('color'):
                        uColorName  = GetXMLTextAttribute(oXMLNode=oXMLColor,uTag='name',bMandatory=True,vDefault='black')
                        uColor      = GetXMLTextValue(oXMLNode=oXMLColor,    uTag='',     bMandatory=True,vDefault='#000000ff')
                        SetVar(uVarName = uColorName, oVarValue = uColor)

                Logger.debug ('TheScreen: Loading Skin Description (redirects)')
                oXMLRedirects = oET_Root.find('redirects')
                if oXMLRedirects is not None:
                    for oXMLRedirect in oXMLRedirects.findall('redirect'):
                        oFrom:cFileName   = cFileName(GetXMLTextAttribute(oXMLNode=oXMLRedirect,uTag='from',bMandatory=True,vDefault=''))
                        oTo:cFileName     = cFileName(GetXMLTextAttribute(oXMLNode=oXMLRedirect,uTag='to',  bMandatory=True,vDefault=''))
                        self.dSkinRedirects[str(oFrom)]=oTo

                Logger.debug ('TheScreen: Loading Skin Description (attributes)')
                oXMLAtts = oET_Root.find('attributes')
                if oXMLAtts is not None:
                    for oXMLAtt in oXMLAtts.findall('attribute'):
                        uAttName = GetXMLTextAttribute(oXMLNode=oXMLAtt,uTag='name',bMandatory=False,vDefault='')
                        uAtt     = ReplaceVars(GetXMLTextAttribute(oXMLNode=oXMLAtt,uTag='att',bMandatory=False,vDefault=''))
                        self.dSkinAttributes[uAttName]=uAtt
                        SetVar(uVarName = uAttName, oVarValue = uAtt)

                if self.dSkinAttributes.get('color font button'):
                    SetVar(uVarName = 'SKIN_FONTCOLOR_BUTTON', oVarValue = self.dSkinAttributes['color font button'])
                    self.dSkinAttributes['color font button']        =  GetColorFromHex(self.dSkinAttributes['color font button'])
                if self.dSkinAttributes.get('color font text'):
                    SetVar(uVarName = 'SKIN_FONTCOLOR_TEXT', oVarValue = self.dSkinAttributes['color font text'])
                    self.dSkinAttributes['color font text']  =  GetColorFromHex(self.dSkinAttributes['color font text'])
                if self.dSkinAttributes.get('color font file'):
                    SetVar(uVarName = 'SKIN_FONTCOLOR_FILE', oVarValue = self.dSkinAttributes['color font file'])
                    self.dSkinAttributes['color font file']          =  GetColorFromHex(self.dSkinAttributes['color font file'])
                if self.dSkinAttributes.get('color border'):
                    SetVar(uVarName = 'SKIN_COLOR_BORDER', oVarValue = self.dSkinAttributes['color border'])
                    self.dSkinAttributes['color border']             =  GetColorFromHex(self.dSkinAttributes['color border'])


            oPathSkinAtlas:cPath = Globals.oPathSkin + 'atlas'
            oPathSkinAtlas.Create()
            Globals.oFnAtlasSkin = cFileName(oPathSkinAtlas) + "skin.atlas"
            CreateAtlas(oPicPath=Globals.oPathSkin+"pics", oAtlasFile=Globals.oFnAtlasSkin, uDebugMsg='Create Skin Atlas Files')

            Globals.oTheScreen.LoadAtlas()
            Globals.oTheScreen.oFonts.ParseFontFromXMLNode(oXMLNode=oET_Root)
            Globals.oTheScreen.oFonts.ParseIconsFromXMLNode(oXMLNode=oET_Root)

        except Exception as e:
            ShowErrorPopUp(uMessage=LogError(uMsg='TheScreen:  __LoadSkinDescription: can\'t load SkinDescription',oException=e))

