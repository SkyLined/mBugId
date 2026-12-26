# mBugId documentation

## Overview

mBugId is a Python module for detecting, analyzing, and identifying
application bugs on Windows using the Windows Debugging Tools (`cdb.exe`).
It can start an executable, attach to process IDs, or debug a UWP application.
The [BugId script](https://github.com/SkyLined/BugId/) is an example consumer.

## Reports and dumps

Register a `"Bug report"` callback to receive each `cBugReport`. Set
`bGenerateReportHTML=True` when constructing `cBugId` to generate HTML; the
report is available as `oBugReport.sReportHTML`. Report contents depend on the
information available to the debugger and may be truncated.

`fSaveDumpToFile(sFilePath, bOverwrite, bFull)` asks cdb to save a dump.
`bFull` selects the full rather than the smaller dump options; it does not
make dump creation automatic.

## Callbacks

Register callbacks with `oBugId.fAddCallback(sEventName, fCallback)`. Event
names are case-sensitive. The first callback argument is the `cBugId` instance.
For process events below, `bIsMainProcess` indicates whether the process is a
main process.

| Event name | Callback arguments after `oBugId` |
| --- | --- |
| `Bug report` | `oBugReport` |
| `Process started` | `oConsoleProcess`, `bIsMainProcess` |
| `Process attached` | `oProcess`, `bIsMainProcess` |
| `Process terminated` | `oProcess`, `bIsMainProcess` |
| `Application debug output` | `oProcess`, `bIsMainProcess`, `asbOutput` (bytes lines) |
| `Failed to apply application memory limits` | `oProcess`, `bIsMainProcess` |
| `Failed to apply process memory limits` | `oProcess`, `bIsMainProcess` |
| `Page heap not enabled` | `oProcess`, `bIsMainProcess`, `bPreventable` |
| `Cdb ISA not ideal` | `oProcess`, `bIsMainProcess`, `sCdbISA`, `bPreventable` |
| `Finished` | none |

This is a selection, not an exhaustive list. The event registry is in
[`cCdbWrapper.py`](cCdbWrapper/cCdbWrapper.py), and the public argument
adaptation is in [`cBugId.py`](cBugId.py). In particular, there are no
`"Exception Detected"` or `"Process Stopped"` events in the registry.

## Resource controls and configuration

The constructor accepts `u0ProcessMaxMemoryUse` and `u0TotalMaxMemoryUse`.
The two memory-limit failure callbacks above report when limits cannot be
applied.

`fSetCheckForExcessiveCPUUsageTimeout` schedules the excessive CPU detector;
`fCheckForExcessiveCPUUsage` requests a check with a callback. Detector
thresholds and intervals are configured in `cBugId.dxConfig`, including
`nExcessiveCPUUsagePercent` and `nExcessiveCPUUsageCheckIntervalInSeconds`.
This is detection, not a configurable CPU usage cap.

`foSetTimeout` schedules a callback against application run time;
`fClearTimeout` cancels a timeout. A timeout does not by itself imply that a
process is terminated or that a bug report is generated.

The constructor also accepts symbol-loading options, including
`bDoNotLoadSymbols`, `asLocalSymbolPaths`, `azsSymbolCachePaths`, and
`azsSymbolServerURLs`. Other settings, including paths to the Windows debugging
tools, are available in [`dxConfig.py`](dxConfig.py).

## Example

```python
from mBugId import cBugId

def fBugReport(oBugId, oBugReport):
  print(oBugReport)

oBugId = cBugId(
  sCdbISA = "x64",
  s0ApplicationBinaryPath = r"C:\path\to\application.exe",
  bGenerateReportHTML = True,
)
oBugId.fAddCallback("Bug report", fBugReport)
oBugId.fStart()
oBugId.fWait()
```

Choose the debugger ISA and target path for the application. Debugging also
requires the matching Windows debugging tools and the module's dependencies.
See [`Tests/fRunASingleTest.py`](Tests/fRunASingleTest.py) for a more complete
example of callback registration and configuration.
