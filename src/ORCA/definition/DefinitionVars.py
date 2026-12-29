# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from collections            import OrderedDict

__all__ = ['cDefinitionVars']

class cDefinitionVars(OrderedDict):
    """ abstraction of the definition vars dict, mainly to allow to include them into elementree
        next two functions required to have a definitionvars object included as an element tree attribute """
    #def __contains__(self,key):
    #    return key in self
    # noinspection PyUnusedLocal
    def encode(self,encoding, decode) ->str:
        """ Dummy to return the number of definition vars """
        return f'{len(self):d} Definitionvars'
