# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from jnius          import autoclass
from android        import mActivity
from kivy.logger    import Logger

Environment = autoclass('android.os.Environment')
Settings    = autoclass('android.provider.Settings')
Intent      = autoclass('android.content.Intent')
Uri         = autoclass('android.net.Uri')
Version     = autoclass('android.os.Build$VERSION')

def CheckPermissions() -> bool:
    """ True, if we can read/write any file in shared storage (incl. files created by others) """

    try:
        if Version.SDK_INT >= 30:
            return Environment.isExternalStorageManager()
        from android.permissions import check_permission, Permission
        return check_permission(Permission.WRITE_EXTERNAL_STORAGE)
    except Exception as e:
        Logger.debug(f'Error on Checkperssions: {e}')
        return False

