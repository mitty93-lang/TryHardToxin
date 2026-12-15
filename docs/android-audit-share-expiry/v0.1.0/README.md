# Android Audit Share Expiry v0.1.0

If you leave the audit dashboard before sending a limited report, the review closes. When you return, open **Review & share limited audit** again to read the current text before sharing. The saved report stays on the device.

The app expires the review on [Android Activity pause](https://developer.android.com/guide/components/activities/activity-lifecycle#onpause). Only the currently open confirmation can hand off to the Android share sheet. The hosted emulator test uses the actual pause/resume transition, opens a fresh dialog, and confirms the Cancel action and the expired dialog's old Share callback do not launch the chooser. The existing test still verifies the preview contains only the API level and screen-lock state.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT. [Download source preview](android-audit-share-expiry-v0.1.0.zip). This archive contains no APK.
