import unittest;
from types import SimpleNamespace;

from mBugId.mStack.cStack import cStack;

class cStackWarningTests(unittest.TestCase):
  def testKnownWarningsBeforeAndAfterHeader(oSelf):
    sbHeader = b"# Child-SP RetAddr Call Site";
    for sbWarning in (
      b"Unable to read dynamic function table list head",
      b"Unable to read dynamic function table entries",
    ):
      with oSelf.subTest(sbWarning = sbWarning):
        oProcess = SimpleNamespace(fasbGetStack = lambda sbCommand: [sbWarning, sbHeader, sbWarning]);
        oThread = SimpleNamespace(o0StackVirtualAllocation = None, fu0GetRegister = lambda sbName: 0);
        oSelf.assertEqual(cStack.foCreate(oProcess, oThread, 10).aoFrames, []);

  def testUnknownWarningIsNotIgnored(oSelf):
    oProcess = SimpleNamespace(fasbGetStack = lambda sbCommand: [b"Unable to read other data"]);
    oThread = SimpleNamespace(o0StackVirtualAllocation = None, fu0GetRegister = lambda sbName: 0);
    with oSelf.assertRaisesRegex(AssertionError, "Unknown stack header"):
      cStack.foCreate(oProcess, oThread, 10);

if __name__ == "__main__":
  unittest.main();
