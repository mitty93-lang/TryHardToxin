# Android Audit Screen Privacy v0.1.0

The Android dashboard now asks Android to keep the app window out of screenshots and non-secure displays. This protects both the summary and the expanded local report. To send a support summary, use **Review & share limited audit**, which previews the API level and screen-lock state before sharing.

The app sets Android's [secure window flag](https://developer.android.com/reference/android/view/WindowManager.LayoutParams#FLAG_SECURE) before creating the dashboard and keeps it enabled while the report opens and closes. The Android tests inspect the actual window flag before reveal, while expanded, and after hiding details. They do not certify screenshot behavior on manufacturer hardware or prevent someone from photographing the screen.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT. [Download the source preview](android-audit-screen-privacy-v0.1.0.zip). No APK is included.
