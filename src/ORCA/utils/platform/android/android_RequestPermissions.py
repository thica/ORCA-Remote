# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

# noinspection PyUnresolvedReferences
from jnius import autoclass
from android.permissions import request_permissions, Permission
from android        import mActivity
from kivy.logger    import Logger

Environment = autoclass('android.os.Environment')
Settings    = autoclass('android.provider.Settings')
Intent      = autoclass('android.content.Intent')
Uri         = autoclass('android.net.Uri')
Version     = autoclass('android.os.Build$VERSION')


def RequestPermissions() -> bool:
    """
    Requests access to shared storage
    Returns True, if the user has been sent to a system dialog/page (app will pause and resume)
    """
    from ORCA.utils.platform import OS_CheckPermissions
    if OS_CheckPermissions():
        return False
    try:
        if Version.SDK_INT >= 30:
            # MANAGE_EXTERNAL_STORAGE can't be requested at runtime, only via the settings page
            oIntent = Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION)
            oIntent.setData(Uri.parse('package:' + mActivity.getPackageName()))
            mActivity.startActivity(oIntent)
        else:
            request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE])
        return True
    except Exception as e:
        Logger.error(f'RequestPermissions: Error requesting storage access: {e}')
        return False