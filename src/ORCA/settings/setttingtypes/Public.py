# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.uix.settings import Settings
from ORCA.settings.setttingtypes.SettingActions                     import SettingActions
from ORCA.settings.setttingtypes.SettingButtons                     import SettingButtons
from ORCA.settings.setttingtypes.SettingColorpicker                 import SettingColorPicker
from ORCA.settings.setttingtypes.SettingFile                        import SettingFile
from ORCA.settings.setttingtypes.SettingNewPath                     import SettingNewPath
from ORCA.settings.setttingtypes.SettingInfo                        import SettingInfo
from ORCA.settings.setttingtypes.SettingNumericFloat                import SettingNumericFloat
from ORCA.settings.setttingtypes.SettingNumericSlider               import SettingNumericSlider
from ORCA.settings.setttingtypes.SettingPicture                     import SettingPicture
from ORCA.settings.setttingtypes.SettingScrollOptions               import SettingScrollOptions
from ORCA.settings.setttingtypes.SettingScrollOptionsWithOptions    import SettingScrollOptionsWithOptions
from ORCA.settings.setttingtypes.SettingVarString                   import SettingVarString

__all__ = ['RegisterSettingTypes']

def RegisterSettingTypes(oSetting:Settings):
    """ Register ORCA "homemade" settings widgets """
    # Button to have buttons on the settings
    oSetting.register_type('buttons', SettingButtons)
    # For more convinient input of numbers
    oSetting.register_type('numericslider', SettingNumericSlider)
    # Bypass a "bug" in kivy, that you can't scroll the original options popup
    oSetting.register_type('scrolloptions',  SettingScrollOptions)
    # An extension to have options on options
    oSetting.register_type('scrolloptionsoptions', SettingScrollOptionsWithOptions)
    # Having a colorpicker (for later use)
    oSetting.register_type('colorpicker', SettingColorPicker)
    # Info widget
    oSetting.register_type('info', SettingInfo)
    # File Picker
    oSetting.register_type('file', SettingFile)
    # New Path Picker
    oSetting.register_type('newpath', SettingNewPath)
    #Pictures
    oSetting.register_type('picture', SettingPicture)
    # Action List
    oSetting.register_type('actions', SettingActions)
    # For more convinient input of numbers
    oSetting.register_type('numericfloat', SettingNumericFloat)
    # To replace vars in strings
    oSetting.register_type('varstring', SettingVarString)

