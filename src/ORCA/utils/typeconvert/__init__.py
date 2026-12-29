# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

"""
Type conversion functions, grouped in one file per public function (with its helper functions)
The public functions are imported here: from ORCA.utils.typeconvert import ToUnicode
"""

from ORCA.utils.typeconvert.ToBool         import ToBool
from ORCA.utils.typeconvert.ToDic          import ToDic
from ORCA.utils.typeconvert.ToFloat        import ToFloat
from ORCA.utils.typeconvert.ToFloat        import ToFloat2
from ORCA.utils.typeconvert.ToHex          import ToHex
from ORCA.utils.typeconvert.ToInt          import ToInt
from ORCA.utils.typeconvert.Version        import ToIntVersion
from ORCA.utils.typeconvert.ToList         import ToList
from ORCA.utils.typeconvert.Version        import ToStringVersion
from ORCA.utils.typeconvert.ToUnicode      import ToUnicode
from ORCA.utils.typeconvert.ToBytes        import ToBytes
from ORCA.utils.typeconvert.EscapeUnicode  import UnEscapeUnicode
from ORCA.utils.typeconvert.EscapeUnicode  import EscapeUnicode
from ORCA.utils.typeconvert.ToUnicode      import DictToUnicode
from ORCA.utils.typeconvert.XMLToDic       import XMLToDic

__all__ = ['ToBool',
           'ToDic',
           'ToFloat',
           'ToFloat2',
           'ToHex',
           'ToInt',
           'ToIntVersion',
           'ToList',
           'ToStringVersion',
           'ToUnicode',
           'ToBytes',
           'UnEscapeUnicode',
           'EscapeUnicode',
           'DictToUnicode',
           'XMLToDic'
          ]
