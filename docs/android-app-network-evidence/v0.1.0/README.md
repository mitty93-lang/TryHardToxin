# Android App Network Evidence v0.1.0

The audit dashboard now shows whether Android grants Internet permission to the installed TryHardToxin app. This gives you a local check of the app's network boundary. Opening an advisory still hands off to your browser, which has separate permissions.

The app uses Android's [checkSelfPermission](https://developer.android.com/reference/android/content/Context#checkSelfPermission(java.lang.String)) and labels each result as granted, not granted, or unavailable. It makes no network request. The actual installed emulator package checks confirm that the merged manifest does not request Internet permission, the package is not granted it, and the dashboard shows that same result. This is an app permission check, not a device-wide network claim.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT. [Download source preview](android-app-network-evidence-v0.1.0.zip). This archive includes no APK.
