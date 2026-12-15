# Android Audit Share Boundary v0.1.0

Open **Verify & export → Review & share limited audit** to see the exact share text. It contains the Android API level and whether a screen lock is configured. Your saved report stays on the device. Cancel closes the preview without opening the share sheet. If Android cannot open the share sheet after confirmation, the app says so.

This source preview contains the app change and a real Android instrumentation regression for the native dialog. It asserts exact field minimization and checks that Cancel does not request the chooser. The separate saved-report regression now exercises the specific pause transition, without requiring a full stop. The CI gate requires exactly five instrumentation tests. [Android Intent reference](https://developer.android.com/reference/android/content/Intent#ACTION_CHOOSER) · [AndroidX test lifecycle reference](https://developer.android.com/reference/androidx/test/core/app/ActivityScenario).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT. This archive contains source and tests, not an APK.

[Download source preview](android-audit-share-boundary-v0.1.0.zip).
