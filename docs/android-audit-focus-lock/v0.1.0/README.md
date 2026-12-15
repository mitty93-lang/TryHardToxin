# Android Audit Focus Lock v0.1.0

Saved audit details now close when the dashboard loses input focus, including when a dialog takes focus while the dashboard is still onscreen. Details stay hidden when focus returns. Select **Show saved report details** to open them again. The saved report itself stays on the device.

The app observes Android's [window-focus callback](https://developer.android.com/reference/android/app/Activity#onWindowFocusChanged(boolean)). Android can keep an Activity resumed even when its window loses focus. The emulator test opens the real limited-share review dialog, waits for the native window-focus event, checks that the Activity stayed resumed and report details closed, then dismisses the dialog and confirms details stayed closed. The existing pause and secure-window checks remain in place.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT. [Download source preview](android-audit-focus-lock-v0.1.0.zip). This archive contains no APK.
