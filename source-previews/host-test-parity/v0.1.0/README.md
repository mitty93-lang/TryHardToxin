# Host Test Parity v0.1.0

**In plain language.** Check whether saved Linux, Windows and macOS qualification runs exercised the same tests and recorded the same outcomes. Equal test totals can hide a missing case and an unexpected replacement; this command compares identities as well as outcomes.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/check_host_test_parity.py \
  --host linux linux.zip TRUSTED_LINUX_SHA256 \
  --host windows windows.zip TRUSTED_WINDOWS_SHA256
```

Supply two to eight labeled archives and their separately trusted digests. The first is the reference. The command reports differences and roster digests, omits verbose diagnostic and skip reason text, and never runs code or accesses a device. Exit 1 means identified test drift; exit 2 means invalid evidence. Consult the [measured qualification replay](EVIDENCE.md).
