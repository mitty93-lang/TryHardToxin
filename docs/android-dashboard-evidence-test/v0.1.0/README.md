# Android Dashboard Evidence Test v0.1.0

This AndroidX instrumentation check exercises the real dashboard in a disposable emulator. It compares the displayed installed app version with Android's own app package metadata, checks that platform version and saved Guardian information are presented separately, and verifies the Verify & export section is marked as an accessibility heading on supported APIs.

The existing instrumentation gate now requires exactly four successful tests. No test was removed or bypassed; SDK 35 and all three hosted emulator APIs remain required. This is a source test archive, not a production APK or physical accessibility certification.

MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
