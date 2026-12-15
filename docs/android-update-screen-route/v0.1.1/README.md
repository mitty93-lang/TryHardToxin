# Android Update Screen Route v0.1.1

This source revision fixes the [SDK 35 compiler error](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49481627470/job/152326270122) in v0.1.0. It uses the [documented Android action string](https://developer.android.com/reference/android/provider/Settings#ACTION_SYSTEM_UPDATE_SETTINGS) instead of referencing the symbol absent from SDK 35. The original tool already used the same string before v0.1.0. No SDK, permission, fallback order, or access-denial handling changed.

Compile the included UpdateScreenRoute.java and UpdateScreenRouteTest.java with JDK 17 using `javac -d build`, then run `java -cp build com.synthicsoft.tryhardtoxin.UpdateScreenRouteTest`. The five routing tests exercise opening the update screen, fallbacks, unavailability and denial. This is source, not a production APK; the exact GitHub run provides Android build evidence separately.

MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
