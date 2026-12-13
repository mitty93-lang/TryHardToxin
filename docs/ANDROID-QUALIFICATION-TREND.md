# Android Qualification Trend

**In plain language.** Compare two TryHardToxin emulator test runs before promoting a build. Give the tool the official artifact lists and three downloaded ZIPs for each run. It returns which checks stopped or started passing, which reported settings changed, and whether the test environment moved. Review the summary without sharing raw emulator logs or fingerprints.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Use the complete GitHub [artifact listing for each intended workflow run](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts). Preserve the trusted response fields while merging pages if necessary. Supply independent run/commit identities and original API 35, 36 and 37.2 archive bytes, in that order. Qualification Run Binding validates the canonical archive identities and hashes. The trend tool then compares eight recorded execution stages, exact SDK evidence, hardening postconditions, emulator environment, and the application and test APK hashes. It emits JSON with fixed control labels, not underlying device or log data.

```sh
python tools/review_qualification_trend.py \
  --base old/artifacts.json 49116946957 e065ac40f78c07b692c3ef2cd1da18cd91fa9ac3 old/35.zip old/36.zip old/37.2.zip \
  --candidate new/artifacts.json 49123622104 b8c6023fbd281449da55a88f0cbb959e7f02b11e new/35.zip new/36.zip new/37.2.zip
```

The first input is the baseline you chose; the tool does not determine commit ancestry. Use only separately trusted GitHub metadata. A missing stage is reported as unrecorded rather than failed or passed. Exit 0 means no regression in the compared recorded evidence, 1 means the evidence needs review, and 2 means the intended inputs could not be verified. A changed APK digest on its own is expected after a rebuild and does not trigger review. A changed fingerprint, missing exact SDK evidence, an omitted current stage, or a changed control does trigger review. Execution success and hardening outcomes are independent: a successful check may record an unverified or nonmatching setting; unchanged control counts can include those states.

This applies to archived emulator evidence. No program execution or interaction with a handset is involved, and no production-signed APK is included.
