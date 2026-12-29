# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import Dict
from typing import List
from typing import Any
from typing import Callable

_ArgCache:dict={}


def getmro(aClass:Any, recurse:Callable) ->List:
    mro = [aClass]
    for base in aClass.__bases__: mro.extend(recurse(base, recurse))
    return mro


def all_members(aClass:Any) -> Dict:
    try:
        # Try getting all relevant classes in method-resolution order
        mro = list(aClass.__mro__)
    except AttributeError:
        # If a class has no _ _mro_ _, then it's a classic class
        mro = getmro(aClass, getmro)
    mro.reverse(  )
    members = {}
    for someClass in mro: members.update(vars(someClass))
    return members

def RemoveNoClassArgs(*,dInArgs:Dict, oObject:Any) -> Dict:
    """ In python3 it triggers an error, if we pass ORCA Args at __Init__ to Kivy Widgets
        so we remove them
    """

    dAllMembers:Dict=_ArgCache.get(oObject.__name__)
    if dAllMembers is None:
        dAllMembers=all_members(oObject)
        _ArgCache[oObject.__name__]=dAllMembers

    dOutArgs:Dict = {}
    for key in dInArgs:
        if key in dAllMembers:
            dOutArgs[key]=dInArgs[key]

    return dOutArgs

