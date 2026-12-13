# Android Manifest Contract Review

**In plain language.** Check whether an Android app declares a new permission, changes which components other apps can reach, or changes backup and network defaults. Give the tool the source manifest and a previously reviewed policy. It reports exactly which approved entries changed, without building the app or touching a device.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

The [Android manifest reference](https://developer.android.com/guide/topics/manifest/manifest-intro) documents app permissions and component declarations. The [application element reference](https://developer.android.com/guide/topics/manifest/application-element) covers backup, debuggability and cleartext options. This checker compares the checked-in XML's requested permissions, explicit component export declarations, binding and provider permission fields, intent actions, categories and data declarations, and selected app-wide flags against a policy reviewed separately. It does not resolve resource expressions, build variants, or library manifests. A literal placeholder in an export field is rejected rather than guessed.

```sh
python tools/review_android_manifest_contract.py \
  --manifest android/app/src/main/AndroidManifest.xml \
  --policy source-previews/android-manifest-contract/v0.1.0/manifest-policy.json
```

Exit 0 means checked declarations match the reviewed policy. Exit 1 means policy drift or missing explicit component export evidence. Exit 2 means unsupported or malformed source/policy input. This is not a review of a merged manifest, runtime privileges, a signed APK or an installed device.
