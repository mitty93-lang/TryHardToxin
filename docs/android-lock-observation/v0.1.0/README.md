# Android Lock Observation v0.1.0

The native dashboard and opt-in limited share distinguish a reported lock from a reported absence of one, and both show **unknown** when Android does not supply a lock reading. This prevents an unavailable service from being presented as a missing lock. The app reads [isDeviceSecure](https://developer.android.com/reference/android/app/KeyguardManager#isDeviceSecure()) and does not change credentials or settings.

The source archive contains the pure Java state logic, dashboard delta, and its tests. With JDK 17, compile the included LockObservation.java and LockObservationTest.java with `javac -d build`, then run `java -cp build com.synthicsoft.tryhardtoxin.LockObservationTest`. No hardware or production APK was tested. MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
