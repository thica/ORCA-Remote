# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__             import annotations
from typing                 import TYPE_CHECKING
from typing                 import List
from typing                 import Dict
from typing                 import Optional
from typing                 import Tuple
import threading
from kivy.uix.popup         import Popup
from kivy.uix.gridlayout    import GridLayout
from kivy.uix.stacklayout   import StackLayout
from kivy.uix.button        import Button
from kivy.uix.widget        import Widget
from kivy.uix.scrollview    import ScrollView
from kivy.metrics           import dp
from kivy.clock             import Clock
from kivy.logger            import Logger
from ORCA.vars.Replace      import ReplaceVars
from ORCA.widgets.core.Label import cLabel
from ORCA.ui.BasePopup      import cBasePopup,SettingSpacer
from ORCA.utils.LogError    import LogError
from ORCA.vars.QueryDict    import TypedQueryDict

from ORCA.Globals import Globals

if TYPE_CHECKING:
    from ORCA.scripttemplates.Template_Discover import cDiscoverScriptTemplate

__all__ = ['cDiscover_List']

# Starting with kivy 2.1, GUI operations are not supported from inside a thread anymore.
# The discover scripts run in threads and send their notifications from there.
# So the notification handlers only store the results (protected by a lock),
# the GUI is updated in the main thread: by a timer and on script end (scheduled by the clock)

# status text of a running discover script
uStatusRunning:str = '$lvar(6039)'

class cScheduledUpdater:
    """ Updates the discover list frequently (in the main thread), while discover scripts are running """
    def __init__(self) -> None:
        self.oDiscover_List:Optional[cDiscover_List] = None

    def Start(self, oDiscover_List:cDiscover_List) -> None:
        """ starts the timer """
        self.oDiscover_List = oDiscover_List
        Clock.schedule_interval(self.CheckByTimer, 2.0)

    def Stop(self) -> None:
        """ stops the timer """
        Clock.unschedule(self.CheckByTimer)

    # noinspection PyUnusedLocal
    def CheckByTimer(self, *args) -> None:
        """ called by the timer """
        if self.oDiscover_List is not None:
            self.oDiscover_List.UpdateResults()

oScheduledUpdater = cScheduledUpdater()

class cDiscoverScriptStatus:
    """ status and results of a single discover script """
    def __init__(self) -> None:
        self.uScriptName:str                            = ''
        self.uScriptTitle:str                           = ''
        self.uScriptStatus:str                          = ''
        self.oScript:Optional[cDiscoverScriptTemplate]  = None
        self.oGrid:Optional[GridLayout]                 = None
        self.aScriptContentLineText:List[List[str]]     = []
        self.aScriptContentLineDevice:List[TypedQueryDict] = []

class cDiscover_List(cBasePopup):
    """ creates a list of all discover results from all scripts """

    def __init__(self) -> None:
        self.oScrollContent:StackLayout                 = StackLayout(size_hint=(None, None))
        self.dScripts:Dict[str,cDiscoverScriptStatus]   = {}
        self.iHashStarted:int                           = 0
        self.iHashEnded:int                             = 0
        self.iHashFound:int                             = 0
        self.aThreads:List[threading.Thread]            = []
        self.oDiscoverListWaitLock                      = threading.Lock()
        self.uScriptTitle:str                           = ''
        # number of running discover scripts (changed only in the main thread)
        self.iThreadCount:int                           = 0
        self.oButton:Optional[Button]                   = None
        # flag, if the results have been changed since the last update of the list (protected by the lock)
        self.bChanged:bool                              = False
        super().__init__()

    def ShowList(self) -> None:
        """ Shows the discover results """

        oScrollContentSingle:GridLayout
        oContent:GridLayout
        oScrollview:ScrollView
        aDiscoverScripts:List[str]
        uDiscoverScriptName:str
        oThread:cThread_Discover

        try:
            # create the popup
            self.iThreadCount = 0

            self.iHashStarted   = Globals.oNotifications.RegisterNotification(uNotification='DISCOVER_SCRIPTSTARTED',   fNotifyFunction=self.NotificationHandler_ScriptStarted,   uDescription='Notification list discovery started')
            self.iHashEnded     = Globals.oNotifications.RegisterNotification(uNotification='DISCOVER_SCRIPTENDED',     fNotifyFunction=self.NotificationHandler_ScriptEnded,     uDescription='Notification list discovery ended')
            self.iHashFound     = Globals.oNotifications.RegisterNotification(uNotification='DISCOVER_SCRIPTFOUND',     fNotifyFunction=self.NotificationHandler_ScriptFoundItem, uDescription='Notification list discovery found item')

            oContent            = GridLayout(cols=1, spacing='5dp')
            oScrollview         = ScrollView( do_scroll_x=False,bar_width='10dp',scroll_type=['bars','content'] )
            self.oPopup         = Popup(content=oContent, title=ReplaceVars('$lvar(5028)'), size_hint=(0.9, 0.9),  auto_dismiss=False)

            #we need to open the popup first to get the metrics
            self.oPopup.open()
            #Add some space on top
            oContent.add_widget(Widget(size_hint_y=None, height=dp(2)))
            aDiscoverScripts = Globals.oScripts.GetScriptListForScriptType('DEVICE_DISCOVER')
            for uDiscoverScriptName in aDiscoverScripts:
                oScrollContentSingle= GridLayout(size_hint=(None, None),size=(self.oPopup.width, dp(10)))
                oScrollContentSingle.bind(minimum_height=oScrollContentSingle.setter('height'))
                oThread = cThread_Discover(uScriptName=uDiscoverScriptName,dParKwArgs={'createlist':1,'oGrid':oScrollContentSingle})
                self.aThreads.append(oThread)
                oThread.start()
                self.iThreadCount+=1

            # finally, add a cancel button to return on the previous panel
            oScrollview.add_widget(self.oScrollContent)
            oContent.add_widget(oScrollview)
            oContent.add_widget(SettingSpacer())

            self.oButton = Button(text='', size=(self.oPopup.width, dp(50)),size_hint=(1, None))
            self.SetButtonText()
            self.oButton.bind(on_release=self.On_Cancel)
            oContent.add_widget(self.oButton)

            #resize the Scrollcontent to fit to all childs. Needs to be done, after the popup has been shown
            Clock.schedule_once(self.SetScrollSize, 0)
            oScheduledUpdater.Start(self)
        except Exception as e:
            LogError(uMsg='Critical error starting discover scripts',oException=e)

    def SetButtonText(self) -> None:
        """ Sets the text of the cancel / close button: number of running scripts and cancel, or close """
        if self.oButton is None:
            return
        if self.iThreadCount <= 0:
            self.oButton.text = ReplaceVars('$lvar(5000)')
        else:
            self.oButton.text = f"[{self.iThreadCount}] {ReplaceVars('$lvar(5045)')}"

    # noinspection PyUnusedLocal
    def SetScrollSize(self, *args) -> None:
        """  Sets the size of the scroll window of the results """
        iHeight: int = 0
        if self.oPopup is None:
            return
        for oChild in self.oScrollContent.children:
            if hasattr(oChild,'minimum_height'):
                iHeight = iHeight+oChild.minimum_height
            else:
                iHeight = iHeight+oChild.height
        self.oScrollContent.size=(self.oPopup.width,iHeight)

    # noinspection PyUnusedLocal
    def On_Cancel(self,oButton) -> None:
        """
        call handler for cancel / close: closes the list immediately
        Still running discover scripts finish in the background, their results are ignored
        """
        if self.oPopup is None:
            return
        oScheduledUpdater.Stop()
        Globals.oNotifications.UnRegisterNotification_ByHash(iHash=self.iHashStarted)
        Globals.oNotifications.UnRegisterNotification_ByHash(iHash=self.iHashEnded)
        Globals.oNotifications.UnRegisterNotification_ByHash(iHash=self.iHashFound)
        cBasePopup.ClosePopup(self)

    def ClosePopup(self) -> None:
        """ will be called by keyhandler, if esc has been pressed """
        self.On_Cancel(self)

    # noinspection PyUnusedLocal
    def NotificationHandler_ScriptStarted(self,*args,**kwargs) -> None:
        """ called by a discover script (in its thread), when it starts """
        oDiscoverScriptStatus:cDiscoverScriptStatus
        try:
            oDiscoverScriptStatus                           = cDiscoverScriptStatus()
            oDiscoverScriptStatus.uScriptName               = kwargs.get('scriptname')
            oDiscoverScriptStatus.uScriptTitle              = kwargs.get('scripttitle')
            oDiscoverScriptStatus.uScriptStatus             = kwargs.get('scriptstatus')
            oDiscoverScriptStatus.oScript                   = kwargs.get('script')
            oDiscoverScriptStatus.oGrid                     = kwargs.get('grid')
            with self.oDiscoverListWaitLock:
                self.dScripts[oDiscoverScriptStatus.uScriptName] = oDiscoverScriptStatus
                self.bChanged = True
        except Exception as e:
            LogError(uMsg='Error on Script started message handler',oException=e)

    # noinspection PyUnusedLocal
    def NotificationHandler_ScriptEnded(self,*args,**kwargs) -> None:
        """ called by a discover script (in its thread), when it has finished. The GUI is updated in the main thread """
        oDiscoverScriptStatus:Optional[cDiscoverScriptStatus]
        uScriptName:str
        try:
            uScriptName = kwargs.get('scriptname')
            with self.oDiscoverListWaitLock:
                oDiscoverScriptStatus = self.dScripts.get(uScriptName)
                if oDiscoverScriptStatus is not None:
                    oDiscoverScriptStatus.uScriptStatus = kwargs.get('scriptstatus')
                self.bChanged = True
            Clock.schedule_once(self.OnScriptEnded, 0)
        except Exception as e:
            LogError(uMsg='Error on Script ended message handler',oException=e)

    # noinspection PyUnusedLocal
    def NotificationHandler_ScriptFoundItem(self,*args,**kwargs) -> None:
        """ called by a discover script (in its thread), when it has found a device """
        oDiscoverScriptStatus:Optional[cDiscoverScriptStatus]
        uScriptName:str
        try:
            uScriptName = kwargs.get('scriptname')
            with self.oDiscoverListWaitLock:
                oDiscoverScriptStatus = self.dScripts.get(uScriptName)
                if oDiscoverScriptStatus is None:
                    Logger.warning(f'Discover: Found item from a script, which has not been started: {uScriptName}')
                    return
                oDiscoverScriptStatus.aScriptContentLineText.append(kwargs.get('line'))
                oDiscoverScriptStatus.aScriptContentLineDevice.append(kwargs.get('device'))
                self.bChanged = True
        except Exception as e:
            LogError(uMsg='Error on Script found message handler',oException=e)

    # noinspection PyUnusedLocal
    def OnScriptEnded(self, *args) -> None:
        """ called in the main thread (scheduled), after a discover script has finished """
        try:
            if self.oPopup is None:
                return
            self.iThreadCount -= 1
            self.SetButtonText()
            self.UpdateResults()
        except Exception as e:
            LogError(uMsg='Error on Script ended handler',oException=e)

    def UpdateResults(self) -> None:
        """ Updates the list of discover results. Must be called in the main thread """
        oDiscoverScriptStatus:cDiscoverScriptStatus
        aSnapshot:List[Tuple[str,str,Optional[GridLayout],Optional[cDiscoverScriptTemplate],List[List[str]],List[TypedQueryDict]]] = []
        aColor:List[float]
        uTitle:str
        uStatus:str
        oGrid:Optional[GridLayout]
        oScript:Optional[cDiscoverScriptTemplate]
        aLineText:List[List[str]]
        aLineDevice:List[TypedQueryDict]
        i:int

        try:
            if self.oPopup is None:
                oScheduledUpdater.Stop()
                return
            if self.iThreadCount <= 0:
                # all scripts have finished, this is the last update
                oScheduledUpdater.Stop()

            # copy the results, as the script threads might add new results, while we create the list
            with self.oDiscoverListWaitLock:
                if not self.bChanged:
                    return
                self.bChanged = False
                for oDiscoverScriptStatus in self.dScripts.values():
                    aSnapshot.append((oDiscoverScriptStatus.uScriptTitle,
                                      oDiscoverScriptStatus.uScriptStatus,
                                      oDiscoverScriptStatus.oGrid,
                                      oDiscoverScriptStatus.oScript,
                                      list(oDiscoverScriptStatus.aScriptContentLineText),
                                      list(oDiscoverScriptStatus.aScriptContentLineDevice)))

            self.oScrollContent.clear_widgets()
            for uTitle, uStatus, oGrid, oScript, aLineText, aLineDevice in aSnapshot:
                if oGrid is None:
                    continue
                oGrid.clear_widgets()
                if uStatus == uStatusRunning:
                    aColor = [0.2, 0.9, 0.9, 1.0]
                else:
                    aColor = [0.9, 0.9, 0.9, 1.0]

                self.oScrollContent.add_widget(cLabel(text=f'{uTitle} [{ReplaceVars(uStatus)}]',
                                                      background_color=[0.2, 0.2, 0.2, 1.0],
                                                      color=aColor,
                                                      size=(self.oPopup.width, dp(30)),
                                                      size_hint=(None, None),
                                                      halign='center'))
                self.oScrollContent.add_widget(oGrid)
                self.oScrollContent.add_widget(SettingSpacer())
                if len(aLineText) > 0 and oScript is not None:
                    oScript.AddHeaders()
                    for i in range(len(aLineText)):
                        oScript.AddLine(aLine=aLineText[i],dDevice=aLineDevice[i])

            Clock.schedule_once(self.SetScrollSize, 0)

        except Exception as e:
            LogError(uMsg='Error on update message handler',oException=e)

class cThread_Discover(threading.Thread):
    """ runs a single discover script. Daemon thread: does not block the app exit """
    def __init__(self, uScriptName:str,dParKwArgs:Dict) -> None:
        super().__init__(daemon=True)
        self.uScriptName:str    = uScriptName
        self.dKwArgs:Dict       = dParKwArgs

    def run(self) -> None:
        """ the thread function """
        try:
            Globals.oScripts.RunScript(self.uScriptName,**self.dKwArgs)
        except Exception as e:
            LogError(uMsg=f'Critical error running discover script {self.uScriptName}',oException=e)
