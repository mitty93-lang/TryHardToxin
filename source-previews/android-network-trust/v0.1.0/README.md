# Android Network Trust v0.1.0

TryHardToxin's main Android manifest still declares no INTERNET permission. It now also links an explicit system-only trust policy with cleartext disabled in the base configuration, so reviewers can detect drift in either declaration. The checker rejects app-defined domain exceptions, debug overrides and custom trust anchors.

```sh
python tools/check_android_network_trust.py android/app/src/main
```

This checks source XML only. It does not make network requests, certify a merged variant, or test framework enforcement. See [Android Network Security Configuration](https://developer.android.com/privacy-and-security/security-config) for platform behavior, including implicit localhost handling on Android 17 or later. This preview contains no installable APK.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
