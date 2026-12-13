# Host Checkpoint Evidence Verify

**In plain language.** Check whether an archived host qualification run really completed, was interrupted, or was still running when its evidence was saved. The verifier now checks the planned order and checkpoint status alongside the original report and log hashes.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/verify_host_qualification.py host-evidence-ubuntu-latest.zip \
  --expect-sha256 b0a0d4dd7f7556a4a220cef95fff479e90e4ebcde05c6d4c59ba8acfc74bf721
```

The example is from [canonical run 49177643438](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49177643438). Use a separately trusted original archive SHA-256. Complete reports must record all five stages; partial checkpoints cannot claim a pass. An interruption must match the final recorded incomplete stage and cannot include an active stage. Legacy reports still verify under their original format and are labeled legacy. Evidence verification does not qualify an APK or run tests on a device.
