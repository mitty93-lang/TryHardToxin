# Android Debug Status v0.1.0

The native dashboard no longer displays raw debugging values without context. An observed 1 is labeled reported enabled. An observed 0 is not treated as proof that debugging is off. Missing and unrecognized values are shown as unavailable. Review the corresponding Developer options entry to confirm the real state.

The [Android Settings.Global reference](https://developer.android.com/reference/android/provider/Settings.Global#ADB_ENABLED) documents that USB ADB reads return 0 for third-party apps. Wireless reporting is treated conservatively as well. No device configuration, ADB connection, or permission was changed.

The archive includes the pure Java formatter, its six tests, and the integration delta. From the extracted ZIP with JDK 17:

```sh
mkdir -p build
javac -d build android/app/src/main/java/com/synthicsoft/tryhardtoxin/DebugStatus.java docs/android-debug-status/v0.1.0/DebugStatusTest.java
java -cp build com.synthicsoft.tryhardtoxin.DebugStatusTest
```

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
