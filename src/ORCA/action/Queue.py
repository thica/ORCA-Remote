# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__                 import annotations
from typing                     import TYPE_CHECKING
import time
from typing                     import List
from typing                     import Union
from copy                       import copy
from threading                  import Lock
from kivy.logger                import Logger
from kivy.clock                 import Clock

from ORCA.ui.ShowErrorPopUp     import ShowErrorPopUp
from ORCA.utils.LogError        import LogError

from ORCA.utils.wait.IsWaiting  import IsWaiting
from ORCA.vars.Replace          import ReplaceVars
from ORCA.action.Action import GetActionID
from ORCA.action.Action import cAction
from ORCA.action.ActionType import eReplaceOption
from ORCA.vars.Access           import GetVar
from ORCA.utils.CheckCondition  import CheckCondition
from ORCA.utils.typeconvert     import ToUnicode
from ORCA.vars.Access           import SetVar
from ORCA.actions.ReturnCode    import eReturnCode

from ORCA.Globals               import Globals

if TYPE_CHECKING:
    from ORCA.widgets.base.Base import cWidgetBase

aActiveQueueStack:List[cQueue]   = []
aInActiveQueueStack:List[cQueue] = []
bStop:bool                       = False
oQueueLock                       = Lock()
# time budget (seconds) per frame for executing actions, before the screen gets updated and touches are handled
fFrameBudget:float               = 0.008
# time budget (seconds) per frame, while the gui is blocked (blockgui): touches are ignored anyway, only the screen needs updates
fFrameBudgetBlocked:float        = 0.030
# the queue runner is scheduled for the next frame (to schedule it only once)
bRunScheduled:bool               = False
# the queues are on hold (wait action) until this time (time.perf_counter), 0.0 = no hold
fHoldUntil:float                 = 0.0

__all__ = ['cQueue',
           'GetActiveQueue',
           'ClearQueue',
           'DumpQueue',
           'GetQueueLen',
           'GetNewQueue',
           'StopQueue',
           'ResumeQueue',
           'ScheduleQueues',
           'RequestFrame',
           'HoldQueues',
           ]


def GetNewQueue() -> cQueue:
    """
    Returns a queue object, either a new one or a re-initialized used one
    :return: cQueue
    """

    oQueue:cQueue
    oQueueLock.acquire()
    if len(aInActiveQueueStack) > 0:
        oQueue = aInActiveQueueStack.pop()
    else:
        oQueue = cQueue()
    oQueue.Reset()
    oQueueLock.release()
    return oQueue

def GetQueueLen() -> int:
    """
    Returns the len of the current queue
    :return: int
    """
    return len(aActiveQueueStack)

def GetActiveQueue() -> cQueue:
    """
    Returns the last (current) queue object
    :return: cQueue
    """
    if GetQueueLen()>0:
        return aActiveQueueStack[-1]
    else:
        return GetNewQueue()

def ClearQueue() -> None:
    """ terminates all queues """
    global fHoldUntil
    global bRunScheduled
    oQueueLock.acquire()
    for oQueue in reversed(aActiveQueueStack):
        oQueue.iActionQueuePos = len(oQueue.aActionQueue)
    oQueueLock.release()
    # a stopped (paused) or held queue must not stay stopped after clearing
    fHoldUntil = 0.0
    # a runner, which has been scheduled delayed by a hold, would delay new actions as well
    Clock.unschedule(RunQueues)
    bRunScheduled = False
    ResumeQueue()



def DumpQueue() -> None:
    """ dumps all queues """
    oQueueLock.acquire()
    iStackNum:int=0
    for oStack in aActiveQueueStack:
        iStackNum+=1
        Logger.debug (f'Action: ========= Start Queue ({iStackNum:d})  ==========')
        oStack.Dump()
        Logger.debug (f'Action: ========= End Queue ({iStackNum:d})  ==========')
    oQueueLock.release()


def StopQueue() -> None:
    """
    Stops the queue (set it on pause)
    :return: None
    """
    global bStop
    bStop = True

def ResumeQueue() -> None:
    """
    Restarts the queue
    :return: None
    """
    global bStop
    bStop = False

def ScheduleQueues(fDelay:float=0.0) -> None:
    """
    Schedules the queue runner for the next frame (or after a delay). The runner is scheduled only once, even if called multiple times
    :param fDelay: The delay in seconds, 0.0 = next frame
    :return: None
    """
    global bRunScheduled
    if bRunScheduled or bStop:
        return
    bRunScheduled = True
    Clock.schedule_once(RunQueues, fDelay)

# noinspection PyUnusedLocal
def RunQueues(*largs) -> None:
    """
    The queue runner (called by the clock): works on the queue stack, starting with the last (top) queue
    :return: None
    """
    global bRunScheduled
    bRunScheduled = False
    if len(aActiveQueueStack) > 0:
        aActiveQueueStack[-1].WorkOnQueue(False)

def RequestFrame(oAction:cAction) -> None:
    """
    Called by an action, which needs a screen update (frame) before the next action is executed (eg showpage, transmitter picture)
    :param oAction: The executed action
    :return: None
    """
    if oAction.oCallingQueue is not None:
        oAction.oCallingQueue.bYield = True

def HoldQueues(oAction:cAction, fSeconds:float) -> None:
    """
    Holds all (not forced) queues for the given time, without blocking the main thread (wait action)
    :param oAction: The executed action
    :param fSeconds: The time to hold in seconds
    :return: None
    """
    global fHoldUntil
    fHoldUntil = time.perf_counter() + fSeconds
    RequestFrame(oAction)

def GetFrameBudget() -> float:
    """
    Returns the time budget per frame for executing actions
    :return: The time budget in seconds
    """
    if Globals.oTheScreen.iBlockCount > 0:
        return fFrameBudgetBlocked
    return fFrameBudget

class cQueue:
    """ represents a single queue object """
    def __init__(self)->None:
        self.aActionQueue:List[cAction] = []
        self.bForceState:bool           = False
        self.iActionQueuePos:int        = 0
        self.uName:str                  = ''
        # set by an action (see RequestFrame), if it needs a screen update before the next action
        self.bYield:bool                = False

    def Reset(self) -> None:
        """ Resets the Queue """
        self.iActionQueuePos   = 0
        del self.aActionQueue[:]
        self.bForceState       = False
        aActiveQueueStack.append(self)
        self.bYield            = False

    def WorkOnQueue(self,bForce:bool) -> Union[eReturnCode,None]:
        """
        Runs the queue

        Forced (bForce): runs this queue synchronously, until it is finished, or an action has started a sub queue (which is not forced)

        Not forced (the queue runner): runs the queue stack. Always the action of the last (top) queue is executed.
        A started sub queue (eg call, forin) and the queue below a finished queue continue within the same frame.
        The run ends, if the time budget of the frame is used, an action requests a frame (see RequestFrame), or we have to wait (interface wait, page transition).
        Then the runner is scheduled for the next frame.
        """

        oQueue:cQueue               = self
        oExecQueue:cQueue
        oAction:cAction
        eRet:eReturnCode            = eReturnCode.Nothing
        eRetReal:eReturnCode
        fRunStart:float             = time.perf_counter()
        fRemaining:float
        bYield:bool

        self.bForceState            = bForce

        # We need to ensure, that only actions in the last queue will be executed
        if self is not aActiveQueueStack[-1]:
            return None

        while True:
            if oQueue.iActionQueuePos < len(oQueue.aActionQueue):
                if not bForce:
                    if bStop:
                        return eRet
                    fRemaining = fHoldUntil - time.perf_counter()
                    if fRemaining > 0.0:
                        ScheduleQueues(fRemaining)
                        return eRet
                    if IsWaiting() or Globals.oTheScreen.bIntransition:
                        ScheduleQueues()
                        return eRet

                oExecQueue    = oQueue
                oAction       = oQueue.aActionQueue[oQueue.iActionQueuePos]
                oQueue.bYield = False
                eRetReal      = oQueue.WorkOnQueueDoAction(oAction=oAction)
                bYield        = oExecQueue.bYield
                if eRetReal!=eReturnCode.Nothing:
                    eRet=eRetReal
                oExecQueue.iActionQueuePos += 1

                if oExecQueue is not aActiveQueueStack[-1]:
                    # the action has started a sub queue (eg call)
                    if bForce:
                        return eRet
                    oQueue = aActiveQueueStack[-1]
                    oQueue.bForceState = False

                if not bForce:
                    if bYield or time.perf_counter() - fRunStart > GetFrameBudget():
                        ScheduleQueues()
                        return eRet
            else:
                del oQueue.aActionQueue[:]
                oQueue.iActionQueuePos=0
                if len(aActiveQueueStack)==1:
                    return eRet
                aInActiveQueueStack.append(aActiveQueueStack.pop())
                if bForce:
                    return eRet
                # continue with the queue below (in the same frame)
                oQueue = aActiveQueueStack[-1]
                oQueue.bForceState = False

    def AddActions(self,*,aActions:List[cAction], oParentWidget:cWidgetBase) -> None:
        """ This functions just adds the action commands to the queue """

        oTmpAction:cAction
        oAction:cAction
        iActionId:int

        for oTmpAction in aActions:
            oAction = copy(oTmpAction)
            oAction.oParentWidget = oParentWidget

            iActionId=oAction.iActionId

            # this enables to any function to call without call statement from an macro, as long as the action exists
            if iActionId==Globals.oActions.oActionType.NoAction:
                if oAction.uActionString.lower()!='noaction':
                    oAction.iActionId=-1
                    aTmpActions = Globals.oActions.GetActionList(uActionName = oAction.uActionString, bNoCopy = True)
                    if aTmpActions is not None:
                        iActionId=aTmpActions[0].iActionId

            if iActionId == Globals.oActions.oActionType.SendCommand:
                self.__InsertToQueue(oAction=cAction(actionname='enabletransmitterpicture'))
            if iActionId == Globals.oActions.oActionType.ShowPage:
                self.__InsertToQueue(oAction=cAction(actionname='PAGESTOPACTIONS', actionstring='call'))

            self.__InsertToQueue(oAction=oAction)

            if iActionId == Globals.oActions.oActionType.ShowPage:
                oTmpAction = copy(oTmpAction)
                uPagenameToCall = oAction.dActionPars.get('pagename','')
                if uPagenameToCall == '':
                    if oAction.oParentWidget is not None:
                        if hasattr(oAction.oParentWidget,'dActionPars'):
                            uPagenameToCall = oAction.oParentWidget.dActionPars.get('pagename','')
                oTmpAction.dActionPars['string'] = 'call'
                oTmpAction.dActionPars['actionname'] = 'PAGESTARTACTIONS'
                oTmpAction.dActionPars['pagename'] = uPagenameToCall
                oTmpAction.dActionPars['currentpagename'] = GetVar(uVarName = 'CURRENTPAGE')
                oTmpAction.iActionId = GetActionID(oTmpAction.dActionPars['string'])
                self.__InsertToQueue(oAction=oTmpAction)
            if iActionId == Globals.oActions.oActionType.SendCommand:
                self.__InsertToQueue(oAction=cAction(actionname='disabletransmitterpicture'))

    def __InsertToQueue(self,*,oAction:cAction) -> None:
        """ insert an action to the latest queue """
        if not oAction.bForce:
            self.aActionQueue.append(oAction)
        else:
            self.WorkOnQueueDoAction(oAction=oAction)
        return

    def WorkOnQueueDoAction(self,*,oAction:cAction) -> eReturnCode:
        """ Executes a single action in a queue (including condition verifying)"""

        eRet:eReturnCode = eReturnCode.Success
        bCheckSuccess:bool = CheckCondition(oPar=oAction, uName=oAction.uActionName)
        oAction.oCallingQueue=self

        if oAction.iActionId==Globals.oActions.oActionType.If:
            # we do the If statement only in case of the condition fails
            if bCheckSuccess:
                Globals.oEvents.LogAction(uTxt='if',oAction=oAction, uAddText='executing actions')
            # we need to run the if command in any way to skip the actions
            bCheckSuccess=not bCheckSuccess

        if bCheckSuccess:
            #We set / replace Action Command Pars by Definition/Button pars
            eRet=self.ExecuteAction(oAction=oAction)
            if eRet!=eReturnCode.Nothing:
                SetVar(uVarName = 'LASTERRORCODE', oVarValue = ToUnicode(eRet))
                if eRet!=eReturnCode.Success:
                    Logger.debug('Action returned LASTERRORCODE '+ ToUnicode(eRet))
        return eRet

    # noinspection PyMethodMayBeStatic
    def ExecuteAction(self,*,oAction:cAction) -> eReturnCode:
        """ Executes a single action in a queue (excluding condition verifying)"""

        eRet: eReturnCode

        try:
            oAction.uActionString=ReplaceVars(oAction.uActionString)
            oFunction=Globals.oEvents.dActionFunctions.get(oAction.iActionId)
            if oFunction:
                eRet = oFunction(oAction)
                return eRet
            else:
                # this enables to use standardactions / actions without call, but assigning parameters like interface and configname

                aActions:List[cAction]=Globals.oActions.GetActionList(uActionName = oAction.uActionString, bNoCopy = True)
                if aActions:
                    # if len(aActions)>1:
                    #     Logger.error(f'you can\'t use multiline actions as short cut, use call instead (Action:{oAction.uActionString})')

                    oFunction=Globals.oEvents.dActionFunctions.get(aActions[0].iActionId)
                    if oFunction:
                        oAction.uActionString=ReplaceVars(aActions[0].uActionString)
                        Globals.oEvents.CopyActionPars(dTarget=oAction.dActionPars,dSource=aActions[0].dActionPars,enReplaceOption=eReplaceOption.eDoNotReplaceTarget)
                        if not oAction.uRetVar:
                            oAction.uRetVar=aActions[0].uRetVar
                        eRet = oFunction(oAction)
                        return eRet
                Logger.error('ExecuteAction: Action not Found:'+oAction.uActionName+':'+oAction.uActionString)
                # Globals.oActions.Dump('')
                return eReturnCode.Error
        except Exception as e:
            uMsg=LogError(uMsg='Error executing Action:'+Globals.oEvents.CreateDebugLine(oAction=oAction, uTxt=''),oException=e)
            ShowErrorPopUp(uMessage=uMsg)
            return eReturnCode.Error

    def Dump(self) -> None:
        """ dumps the queue """

        i:int
        oAction:cAction

        Logger.debug ('Action: ********* Start Dump  *********')
        Logger.debug (f'Action: QuePos: {self.iActionQueuePos:d}')
        for i,oAction in enumerate(self.aActionQueue):
            Logger.debug (Globals.oEvents.CreateDebugLine(oAction=oAction, uTxt=str(i)))
        Logger.debug ('Action: ********* End Dump  *********')

    def Goto(self, uLabel:str) -> bool:
        oTmpAction: cAction
        i: int = 0
        for oTmpAction in self.aActionQueue:
            if oTmpAction.uActionName == uLabel:
                self.iActionQueuePos = i - 1
                return True
            i = i + 1
        return False
