# Android Device Admin Declaration Review

**In plain language.** Check whether TryHardToxin's Android administrator declaration asks for extra privileges. Give the tool the source manifest, the app's resource directory and a separately reviewed policy. It follows the administrator XML reference and reports unexpected permission, action or policy changes without enabling admin access or connecting to a device.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Android's [Device Administration documentation](https://developer.android.com/work/device-admin) describes the manifest receiver, binding permission and administrator XML policy declaration. This tool checks the source receiver's literal resource reference, exported flag, binding permission and actions, and the policy sets declared in the referenced default and supported qualified XML resources in the supplied directory. The reviewed baseline declares no administrator policies in its `uses-policies` resource element.

```sh
python tools/review_android_admin_declarations.py \
  --manifest android/app/src/main/AndroidManifest.xml \
  --res-dir android/app/src/main/res \
  --policy source-previews/android-admin-declaration-review/v0.1.0/admin-policy.json
```

Exit 0 means the declarations match the policy, 1 indicates policy or receiver drift, and 2 means the supplied manifest or resource definitions are unsupported or unverifiable. The tool does not model Gradle merge precedence, inspect packages or devices, enroll an administrator, or infer effective privileges. It analyzes only the supplied source directory.
