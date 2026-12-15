# Android Disclosure Instrumentation v0.1.0

This AndroidX instrumentation test verifies the real dashboard's saved-report disclosure lifecycle: details start collapsed, an explicit tap reveals them, and leaving and returning to the foreground collapses them again. The test uses the synthetic hosted personal-mode emulator setup. It does not interact with a live device or open any external destination.

This ZIP contains the exact test source. The canonical Qualification workflow compiles it using SDK 35 and runs it with the existing API 35, 36 and 37.2 emulator suite. It is a source test preview, not an installable or production-qualified APK.

MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
