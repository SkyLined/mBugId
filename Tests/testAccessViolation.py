import importlib, unittest;
from types import SimpleNamespace;
from unittest.mock import Mock, patch;

oModule = importlib.import_module("mBugId.mBugReport.cBugReport_foAnalyzeException_STATUS_ACCESS_VIOLATION");

class cAccessViolationTests(unittest.TestCase):
  def fsAnalyzeInstruction(oSelf, sbInstruction, uReportedAccessType):
    oProcess = SimpleNamespace(oCdbWrapper = object());
    oProcess.fasbExecuteCdbCommand = Mock(side_effect = [[], [], [sbInstruction], []]);
    oReport = SimpleNamespace(fAddMemoryRemark = Mock(), o0Stack = None, s0BugDescription = "Access violation");
    oException = SimpleNamespace(auParameters = [uReportedAccessType, 0]);
    with patch.object(oModule, "fUpdateReportForProcessThreadAccessViolationTypeIdAddressAndOptionalSize") as fUpdate:
      oModule.cBugReport_foAnalyzeException_STATUS_ACCESS_VIOLATION(oReport, oProcess, object(), oException);
    return fUpdate.call_args.args[4];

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

  def testPrefixedStringMovePreservesReportedAccessType(oSelf):
    sbInstruction = b"00001000 f3a4 rep movsb byte ptr [rdi],byte ptr [rsi] ds:00000000=????????";
    oSelf.assertEqual(oSelf.fsAnalyzeInstruction(sbInstruction, 0), "R");
    oSelf.assertEqual(oSelf.fsAnalyzeInstruction(sbInstruction, 1), "W");

  def testVectorMoveInstructions(oSelf):
    for sbInstruction in (b"vmovsh", b"vmovw", b"vmovups"):
      with oSelf.subTest(sbInstruction = sbInstruction):
        sbMemory = (b"xmmword" if sbInstruction == b"vmovups" else b"word") + b" ptr [rax]";
        oSelf.assertEqual(oSelf.fsAnalyzeInstruction(
          b"00001000 c5f8 " + sbInstruction + b" xmm0," + sbMemory + b" ds:00000000=????????", 0
        ), "R");
        oSelf.assertEqual(oSelf.fsAnalyzeInstruction(
          b"00001000 c5f8 " + sbInstruction + b" " + sbMemory + b",xmm0 ds:00000000=????????", 1
        ), "W");
    oSelf.assertEqual(oSelf.fsAnalyzeInstruction(
      b"00001000 c5f8 vmulps xmm0,xmm1,xmmword ptr [rax] ds:00000000=????????", 0
    ), "R");

if __name__ == "__main__":
  unittest.main();
