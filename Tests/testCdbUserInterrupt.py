import threading, unittest;
from unittest.mock import patch;

from mBugId import cBugId;
from mBugId.cCdbWrapper.cCdbWrapper_cHelperThread import cCdbWrapper_cHelperThread;
from mBugId.cCdbWrapper.cCdbWrapper_fasbReadOutput import cCdbWrapper_fasbReadOutput;

class cCdbStoppedException(Exception):
  pass;

class cPipe:
  def __init__(oSelf, sbData):
    oSelf.oData = iter(sbData);
  def fu0ReadByte(oSelf):
    return next(oSelf.oData, None);

class cCdbProcess:
  def __init__(oSelf):
    oSelf.bIsRunning = True;
    oSelf.oStdOutPipe = cPipe(b"-- User interrupt\r\n");
  def fbTerminate(oSelf, *axArguments):
    oSelf.bIsRunning = False;
    return True;

class cWrapper:
  cCdbStoppedException = cCdbStoppedException;
  def __init__(oSelf):
    oSelf.aoActiveHelperThreads = [];
    oSelf.bGenerateReportHTML = False;
    oSelf.bCdbIsRunning = True;
    oSelf.bCdbUserInterrupt = False;
    oSelf.bCdbWasTerminatedOnPurpose = False;
    oSelf.n0ActivityReportIntervalInSeconds = None;
    oSelf.oCdbConsoleProcess = cCdbProcess();
    oSelf.asEvents = [];
  def fbFireCallbacks(oSelf, sEvent, *axArguments):
    oSelf.asEvents.append(sEvent);
    return True;
  def fTerminate(oSelf):
    oSelf.bCdbWasTerminatedOnPurpose = True;
    oSelf.oCdbConsoleProcess.fbTerminate();

class cCdbUserInterruptTests(unittest.TestCase):
  def testWorkerInterruptIsPropagatedByWait(oSelf):
    oWrapper = cWrapper();
    aoUncaughtExceptions = [];
    with patch.object(threading, "excepthook", side_effect = lambda oArgs: aoUncaughtExceptions.append(oArgs.exc_type)):
      oThread = cCdbWrapper_cHelperThread(
        oWrapper, "test", cCdbWrapper_fasbReadOutput, oWrapper, bVital = True,
      );
      oThread.fStart();
      oThread.fWait();
    oSelf.assertEqual(aoUncaughtExceptions, []);
    oSelf.assertTrue(oWrapper.bCdbUserInterrupt);
    oSelf.assertTrue(oWrapper.bCdbWasTerminatedOnPurpose);
    oSelf.assertFalse(oWrapper.oCdbConsoleProcess.bIsRunning);
    oSelf.assertFalse(oThread.bIsRunning);
    oSelf.assertNotIn("Internal exception", oWrapper.asEvents);

    class cRunningLock:
      def fWait(oLock):
        pass;
    oBugId = object.__new__(cBugId);
    oBugId._cBugId__bStarted = True;
    oBugId._cBugId__oRunningLock = cRunningLock();
    oBugId._cBugId__oCdbWrapper = oWrapper;
    with oSelf.assertRaises(KeyboardInterrupt):
      oBugId.fWait();

  def testOtherOutputAndNormalWait(oSelf):
    oWrapper = cWrapper();
    oWrapper.oCdbConsoleProcess.oStdOutPipe = cPipe(b"not -- User interrupt\r\n0:000> ");
    oWrapper.sCdbISA = "x64";
    oSelf.assertEqual(cCdbWrapper_fasbReadOutput(oWrapper), [b"not -- User interrupt"]);
    oSelf.assertFalse(oWrapper.bCdbUserInterrupt);
    class cRunningLock:
      def fWait(oLock):
        pass;
    oBugId = object.__new__(cBugId);
    oBugId._cBugId__bStarted = True;
    oBugId._cBugId__oRunningLock = cRunningLock();
    oBugId._cBugId__oCdbWrapper = oWrapper;
    oBugId.fWait();

if __name__ == "__main__":
  unittest.main();
