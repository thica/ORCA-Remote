# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                        import Logger
from kivy.uix.floatlayout               import FloatLayout
from kivy.uix.image                     import Image

from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs
from ORCA.utils.Atlas                   import ToAtlas
from ORCA.utils.typeconvert             import ToUnicode
from ORCA.settings.setttingtypes.SettingFile import SettingFile
from ORCA.utils.typeconvert         import UnEscapeUnicode
from ORCA.utils.typeconvert         import EscapeUnicode
from ORCA.utils.FileName import cFileName


from ORCA.Globals import Globals

__all__ = ['SettingPicture']

class SettingPicture(SettingFile):
    """ let the user select a picture from a folder """
    def __init__(self, **kwargs):

        self.oLayout:FloatLayout = FloatLayout(size_hint=(1, 1))
        super(SettingPicture, self).__init__(**RemoveNoClassArgs(dInArgs=kwargs,oObject=SettingFile))
        oFnPic:cFileName = cFileName()

        try:
            oFnPic              = cFileName().ImportFullPath(uFnFullName=self.value)
            self.oPic:Image     = Image(source=UnEscapeUnicode(ToAtlas(oFileName=oFnPic)),size_hint=(1, 1), pos_hint={'x':0.0, 'y':0.0})
            oFnBack:cFileName   = cFileName(Globals.oPathResources + 'pics') + 'imagepicker_background.png'
            self.oBack:Image    = Image(source=ToAtlas(oFileName=oFnBack),size_hint=(1, 1), pos_hint={'x':0.0, 'y':0.0})
            self.oLayout.add_widget(self.oBack)
            self.oLayout.add_widget(self.oPic)
            self.add_widget(self.oLayout)
            self.content.children[1].text=''
        except Exception as e:
            uMsg=f'Settings: Picture: can\'t load image file: {ToUnicode(e)} File: {oFnPic}'
            Logger.error (uMsg)

    def set_value(self, section, key, value):
        value=EscapeUnicode(value)
        return super().set_value(section, key, value)


    def _validate(self, instance) -> None:
        """ displays the folder """

        SettingFile._validate(self,instance)
        self.oPic.source=ToAtlas(oFileName=cFileName(self.value))
        self.content.children[1].text=''

