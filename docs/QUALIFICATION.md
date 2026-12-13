# Qualification ledger — 0.3.0 source preview

## Executed locally
- Host: 41/41 Python stateful tests; previous 28 + 13 autonomous regression tests.
- Mobile policy engine: 11/11 JVM synthetic tests using the actual shared Java logic and a fake Android adapter.
- Previous published revision 8373b731: host CI Windows, Linux, macOS passed; mobile CI failed because sdkmanager was not found on PATH (run 49070272332).
- Current CI explicitly provisions Android SDK tools before APK compilation and Android 17 QPR2 instrumentation. This change is not yet qualified by an actual emulator.

## Release criteria
- Actual Android SDK compile, emulator boot, Android framework policy verification, Samsung One UI hardware, production APK signing, and anonymous mirrors remain unverified. Neither synthetic tests nor a policy setting proves absence of an implant. No claim of universal APT neutralization.
