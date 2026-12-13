# Android Qualification Run Binding v0.1.0

**In plain language.** Match three Android emulator evidence ZIPs to the exact
TryHardToxin test run you are reviewing. The offline tool checks the recorded
GitHub run and commit, the archive sizes and hashes, and the Android result
inside each ZIP. Use it when reviewing a saved qualification set from CI.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.

## Engineering About

This MIT-licensed source preview adds a local check for Android APIs 35,
36 and 37.2. It accepts the canonical artifact-list format and delegates
checks for Android version, required emulator steps and common debug build
hashes to the prior matrix reviewer. Use the [CLI guide](../../../docs/ANDROID-QUALIFICATION-RUN-BINDING.md)
and [verification evidence](EVIDENCE.md). No production APK or raw emulator
artifacts are included.
