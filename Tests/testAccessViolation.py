import importlib, unittest;
from types import SimpleNamespace;
from unittest.mock import Mock, patch;

oModule = importlib.import_module("mBugId.mBugReport.cBugReport_foAnalyzeException_STATUS_ACCESS_VIOLATION");

class cAccessViolationTests(unittest.TestCase):
  def testZeroInstructionPointer(oSelf):
    oProcess = SimpleNamespace(oCdbWrapper = object());
    oProcess.fasbExecuteCdbCommand = Mock(side_effect = [[], [], [b"00000000 ?? ???"], []]);
    oReport = SimpleNamespace(fAddMemoryRemark = Mock(), o0Stack = None, s0BugDescription = "Access violation");
    oException = SimpleNamespace(auParameters = [0, 123]);
    with patch.object(oModule, "fUpdateReportForProcessThreadAccessViolationTypeIdAddressAndOptionalSize") as fUpdate:
      oResult = oModule.cBugReport_foAnalyzeException_STATUS_ACCESS_VIOLATION(oReport, oProcess, object(), oException);
    oSelf.assertIs(oResult, oReport);
    oReport.fAddMemoryRemark.assert_called_once_with("Access violation", 0, None);
    oSelf.assertEqual(fUpdate.call_args.args[4:6], ("E", 0));

if __name__ == "__main__":
  unittest.main();
