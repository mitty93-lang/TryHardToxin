# Host interruption and qualification replay

A controlled local run using harmless Python subprocesses completed its first stage. After its second stage wrote diagnostic output, the independent harness observed the active-stage checkpoint and sent an interrupt to that isolated local process group. The driver returned exit 130. The ledger preserved both the first passed stage and the incomplete second stage with exact log hashes, and the third stage did not run.

The ordinary host qualification command was also replayed against source and its deterministic extracted preview. No workflow, device operation, or APK is part of this release.
