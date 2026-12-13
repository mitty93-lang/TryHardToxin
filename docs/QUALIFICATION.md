# Qualification ledger — 0.2.0 source preview

## Executed

- Round 1: 15/15 stateful synthetic-device tests passed.
- Round 2: 28/28 tests passed (13 additional regression tests); 0 failures.
- Python bytecode compilation: passed.
- Test runner exercises normal audit, hardening, conditional rollback, ambiguous/offline/unauthorized/wireless connections, existing device management, low battery, wrong OTA model/fingerprint, checksum mismatch, downgrade/wipe, canceled OTA, recovery failure, mismatched post-update build, offline feed failures, CVE candidate mapping, report manifest, and invalid metadata.

See `test-run.log` for actual output. Fixtures simulate device output; they are not real Samsung or Android execution.

## Not executed / release gates

- SDK retrieval attempt: `curl` could not resolve `dl.google.com` (see `sdk-access.log`). No Android SDK or emulator was present in the build runtime. JDK present; no Android SDK/Gradle. APK compile, signing, installation and instrumentation not executed here.
- Android 17 QPR2 (API 37.2): reproducible AVD runner and CI workflow included. Actual system image boot and app launch unverified.
- Samsung Galaxy A / One UI: real device/OEM updater, boot-chain behavior, app-store workflows, managed-owner policy and cross-carrier tests are unverified. Use Samsung Remote Test Lab and authorized physical devices; do not treat generic AOSP as One UI.
- Windows PowerShell / macOS runtime not executed in this Linux environment. CI matrix defines these checks.
- Public release signing, mirrors, and distribution integrity not qualified.

This is a source preview, not a production-certified release.
