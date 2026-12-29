# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                             import Union
from kivy.uix.boxlayout                 import BoxLayout
from kivy.uix.popup                     import Popup
from kivy.uix.colorpicker               import ColorPicker
from kivy.uix.settings                  import SettingNumeric

from ORCA.vars.Replace                  import ReplaceVars
from ORCA.widgets.core.MultiLineButton  import cMultiLineButton
from ORCA.settings.setttingtypes.Base   import SettingSpacer
from ORCA.utils.RemoveNoClassArgs       import RemoveNoClassArgs

__all__ = ['SettingColorPicker']

class SettingColorPicker(SettingNumeric):
    """ A colorpicker settings """
    def __init__(self, **kwargs):
        super(SettingColorPicker, self).__init__(**RemoveNoClassArgs(dInArgs=kwargs,oObject=SettingNumeric))
        self.newvalue = ''
        self.oColorpicker:Union[ColorPicker,None] = None

    def _create_popup(self, instance) -> None:
        """ create popup layout  """
        oContent:BoxLayout = BoxLayout(orientation='vertical', spacing='5dp')
        self.popup = popup = Popup(title=self.title,content=oContent, size_hint=(0.9, 0.9))

        # Create the slider used for numeric input
        oColorpicker:ColorPicker = ColorPicker()
        self.oColorpicker = oColorpicker

        oContent.add_widget(oColorpicker)
        oContent.add_widget(SettingSpacer())

        oBtn:cMultiLineButton

        # 2 buttons are created for accept or cancel the current value
        oBtnlayout:BoxLayout = BoxLayout(size_hint_y=None, height='50dp', spacing='5dp')
        oBtn = cMultiLineButton(text=ReplaceVars('$lvar(5008)'), halign='center', valign='middle')
        oBtn.bind(on_release=self._validate)
        oBtnlayout.add_widget(oBtn)
        oBtn = cMultiLineButton(text=ReplaceVars('$lvar(5009)'), halign='center', valign='middle')
        oBtn.bind(on_release=self._dismiss)
        oBtnlayout.add_widget(oBtn)
        oContent.add_widget(oBtnlayout)
        oColorpicker.bind(color= self.On_Color)
        # all done, open the popup !

        oColorpicker.hex_color = self.value

        popup.open()

    # noinspection PyUnusedLocal
    def On_Color(self,instance:ColorPicker, value) -> None:
        """ called, when a color is selected """
        self.newvalue = instance.hex_color

    def _validate(self, instance:ColorPicker) -> None:
        """ User input ended """
        self._dismiss()
        if self.newvalue:
            self.value = self.newvalue


