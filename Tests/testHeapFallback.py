import importlib, unittest;
from types import SimpleNamespace;
from unittest.mock import Mock, patch;

oModule = importlib.import_module("mBugId.mProcess.cProcess_fo0GetWindowsHeapManagerDataForAddressNearHeapBlock");

class cHeapFallbackTests(unittest.TestCase):
  def testFallbackForOldAndNewHeapMessages(oSelf):
    for asbMessage in [
      [
        b"the `!heap -p' commands in exts.dll have been replaced",
        b"with equivalent commands in ext.dll.",
        b"if you are in a kd session, use `!ext.heap -p`",
      ],
      [b"No export heap found"],
    ]:
      with oSelf.subTest(asbMessage = asbMessage):
        oProcess = SimpleNamespace(sISA = "x64", uId = 1);
        oProcess.fasbExecuteCdbCommand = Mock(side_effect = [asbMessage, []]);
        oAllocation = SimpleNamespace(bFree = False, bReserved = False);
        with patch.object(oModule, "gbUseExtHeap", False), patch.object(oModule, "cVirtualAllocation", return_value = oAllocation):
          oSelf.assertIsNone(oModule.cProcess_fo0GetWindowsHeapManagerDataForAddressNearHeapBlock(oProcess, 0x10000));
        oSelf.assertEqual(oProcess.fasbExecuteCdbCommand.call_count, 2);
        oSelf.assertTrue(oProcess.fasbExecuteCdbCommand.call_args.kwargs["sbCommand"].startswith(b"!ext.heap "));

  def testMissingExtensionReportsInstallationProblem(oSelf):
    oProcess = SimpleNamespace(sISA = "x64", uId = 1);
    oProcess.fasbExecuteCdbCommand = Mock(return_value = [b"Error: Failed to load extension ext"]);
    oAllocation = SimpleNamespace(bFree = False, bReserved = False);
    with patch.object(oModule, "gbUseExtHeap", True), patch.object(oModule, "cVirtualAllocation", return_value = oAllocation):
      with oSelf.assertRaisesRegex(AssertionError, "Windows Debugging Tools"):
        oModule.cProcess_fo0GetWindowsHeapManagerDataForAddressNearHeapBlock(oProcess, 0x10000);

  def testEmptyOutputDoesNotEnableFallback(oSelf):
    oProcess = SimpleNamespace(sISA = "x64", uId = 1);
    oProcess.fasbExecuteCdbCommand = Mock(return_value = []);
    oAllocation = SimpleNamespace(bFree = False, bReserved = False);
    with patch.object(oModule, "gbUseExtHeap", False), patch.object(oModule, "cVirtualAllocation", return_value = oAllocation):
      oSelf.assertIsNone(oModule.cProcess_fo0GetWindowsHeapManagerDataForAddressNearHeapBlock(oProcess, 0x10000));
      oSelf.assertFalse(oModule.gbUseExtHeap);
    oSelf.assertEqual(oProcess.fasbExecuteCdbCommand.call_count, 1);

if __name__ == "__main__":
  unittest.main();
