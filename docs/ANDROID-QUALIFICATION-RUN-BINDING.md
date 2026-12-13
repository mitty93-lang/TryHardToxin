# Android Qualification Run Binding

**In plain language.** If you downloaded three Android emulator reports,
this check tells you whether they came from the same TryHardToxin build
you intended to review. Give it the archived GitHub artifact list, the
expected run ID and commit, and the three original ZIPs. It checks the
file hashes and whether each report belongs to the correct Android version
before treating them as one set. It does not connect to an Android device.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Use a complete JSON listing from the [GitHub Actions artifact API](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts)
for the independently chosen canonical workflow run. When there are several
pages, combine the artifacts without changing their fields and preserve the
total from the trusted response. The required names are
`emulator-evidence-35`, `emulator-evidence-36`, and `emulator-evidence-37.2`.
The tool checks the name, artifact ID, canonical API paths, repository,
`main` commit, exact byte size and SHA-256. It rejects duplicate or missing
scopes and delegates verified files to the existing
[Android Qualification Matrix Review](ANDROID-QUALIFICATION-MATRIX.md).

```sh
python tools/review_qualification_run_binding.py \
  --metadata artifacts.json --run-id 49116946957 \
  --head-sha e065ac40f78c07b692c3ef2cd1da18cd91fa9ac3 \
  --bundle 35 api35.zip --bundle 36 api36.zip --bundle 37.2 api37_2.zip
```

This example shows a verified historical emulator run. Use the relevant run
and commit independently selected from the canonical GitHub repository for
a different release. The command accepts archived metadata and existing ZIPs;
it does not download either or need credentials. A metadata file is a trust
input, not a signature: an untrusted party that supplies both the metadata
and the archives can forge the apparent relationship. Preserve the official
metadata separately, and do not share raw device reports.

Exit 0 means the expected artifact bindings and recorded emulator matrix match.
Exit 1 means the files were bound but one or more existing matrix checks
require review. Exit 2 means the inputs could not be bound or verified. This is
an engineering source preview; it does not install, sign or certify an APK,
verify Samsung hardware, or assert that recent tests ran on a physical device.
