# Android Instrumentation Coverage Verify

**In plain language.** Make sure each Android emulator actually ran the expected test suites, instead of relying on a green job badge. Give the tool trusted GitHub metadata, the original report ZIPs and a reviewed suite-count policy. It shows which exact API ran the expected counts and flags missing or reduced coverage.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Use a complete [GitHub Actions artifact listing](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts) for the independently selected canonical main commit and run. This checker verifies the three original API archives, confirms exact scope and successful overall qualification records, and reconciles each compact AndroidX runner suite progress line with its terminal executed count. The reviewed policy requires exact test counts per suite per API.

```sh
python tools/verify_android_instrumentation_coverage.py \
  --metadata artifacts.json --run-id 49155079085 --head-sha 4a720c069364c537d196a34e9b1d29fd95d921e0 \
  --policy source-previews/android-instrumentation-coverage/v0.1.0/instrumentation-policy.json \
  --bundle 35 emulator-evidence-35.zip --bundle 36 emulator-evidence-36.zip \
  --bundle 37.2 emulator-evidence-37.2.zip
```

Exit 0 means all expected suite counts match, 1 means verified evidence requires review, and 2 means that the archives or supported compact report format could not be verified. An execution count does not identify individual test methods or establish code coverage. The command does not launch Android, execute exported evidence, or qualify a production APK.
