# Android Backup Policy v0.1.0

TryHardToxin keeps app data out of the documented Android cloud backup and Android-to-Android transfer domains by adding explicit exclusions to its existing backup opt-out. This matters because some manufacturers handle device transfer separately from the manifest's general backup flag.

From the extracted source preview, check the manifest and XML resources offline:

```sh
python tools/check_android_backup_policy.py android/app/src/main
```

The check covers the app's main source manifest and the Android 11-and-earlier, Android 12+ cloud, and Android 12+ device-transfer rule sets. It does not test transfer on hardware, cross-platform transfer, or merged third-party build variants. This release contains source, not an installable APK. Android documents the formats and the manufacturer's transfer behavior in [Auto Backup](https://developer.android.com/identity/data/autobackup).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
