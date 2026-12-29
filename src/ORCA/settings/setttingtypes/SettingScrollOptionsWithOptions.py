# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from kivy.logger                                      import Logger
from ORCA.settings.setttingtypes.SettingScrollOptions import SettingScrollOptions
from ORCA.settings.setttingtypes.SettingScrollOptions import ScrollOptionsPopUp

__all__ = ['SettingScrollOptionsWithOptions']

class SettingScrollOptionsWithOptions(SettingScrollOptions):
    """ showing a sub scroll options setting from a scroll option """
    def __init__(self, **kwargs):

        self.aSubOptions = []
        self.aSubOption  = []
        self.subpopup    = None
        self.uOption     = None
        self.oSubScrollOptionsPopup = None
        self.register_event_type('on_release')
        super(SettingScrollOptionsWithOptions, self).__init__(**kwargs)
        for aSubOptions in kwargs['suboptions']:
            self.aSubOptions.append(aSubOptions)
        if not len(self.aSubOptions)==len(self.options):
            Logger.debug('Warning: SubScrollOptions do not match Scrolloptions')

    def _set_option(self, instance):
        """ called when the first option is selected """
        iIndex=self.GetSelectedIndex(instance)
        if iIndex<=len(self.aSubOptions):
            self.aSubOption=self.aSubOptions[iIndex]
            if len(self.aSubOption) > 0:
                self.uOption=instance.text
                self._create_subpopup(instance)
            else:
                self.value = '%s:%s'%(instance.text,'')
                self.popup.dismiss()
        else:
            self.value = '%s:%s'%(instance.text,'')
            self.popup.dismiss()

    def _set_suboption(self, instance):
        """ called, when the second option is selected """
        self.value = '%s:%s'%(self.uOption,instance.text)
        self.subpopup.dismiss()
        self.popup.dismiss()

    def GetSelectedIndex(self, instance):
        """ gets the selected option index """
        i=0
        for option in self.options:
            if option == instance.text:
                return i
            i+=1
        return 0

    # noinspection PyUnusedLocal
    def _create_subpopup(self, instance):
        kwargs={'title':self.uOption,'options':self.aSubOption}
        self.oSubScrollOptionsPopup=ScrollOptionsPopUp(**kwargs)
        self.oSubScrollOptionsPopup.CreatePopup(self.value,self._set_suboption,None)
        self.subpopup=self.oSubScrollOptionsPopup.popup

