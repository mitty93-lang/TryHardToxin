# Android Build Contract Review

**In plain language.** Check whether a proposed Android app build still declares the SDK support, Java settings and test-library versions your team approved. Give the tool both local Gradle files and your reviewed policy. It reports what changed without starting Gradle, downloading dependencies or touching a device.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

[Android's build documentation](https://developer.android.com/build) explains how module and project build declarations determine SDK settings and plugin versions. This tool recognizes the literal Groovy syntax used by this repository. It compares compile, minimum and target API levels; Java source and target; root Android Gradle Plugin version; and the exact directly declared instrumentation dependency pins. Review and own the policy separately from proposed source changes.

```sh
python tools/review_android_build_contract.py \
  --root-build android/build.gradle --app-build android/app/build.gradle \
  --policy source-previews/android-build-contract/v0.1.0/build-policy.json
```

Exit 0 means the declarations match the reviewed policy. Exit 1 reports literal differences or an invalid SDK ordering. Exit 2 indicates malformed or unsupported inputs, including dynamic or otherwise unreviewed configuration. This is a check of explicit declarations, not Gradle's effective graph, transitive dependencies, toolchain presence, Android runtime behavior or APK signing.
