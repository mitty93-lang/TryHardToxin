# Android Qualification Matrix Review

Before treating three CI emulator reports as one qualification set, verify the original archives, the exact Android versions and that the same application and test builds were used throughout.

```sh
python tools/review_android_qualification_matrix.py \\\n  --bundle 35 SHA256_OF_API35 api35.zip \\\n  --bundle 36 SHA256_OF_API36 api36.zip \\\n  --bundle 37.2 SHA256_OF_API37_2 api37_2.zip
```

Supply a distinct SHA-256 for each archive from the trusted [GitHub Actions artifact record](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts) for the intended workflow, without its `sha256:` prefix. The tool checks existing audit receipts, recorded image and API, boot, install, instrumentation, audit and review completion, and matching debug app and test APK digests. It rejects an incomplete scope and distinguishes a 37.0 result from 37.2.

Exit 0 means all recorded results match and both APK digests agree across the three scopes. Exit 1 identifies a recorded API, required check, or APK consistency problem. Exit 2 indicates bad inputs or an unverifiable bundle. Reports omit image fingerprints, contents and digests. This compares test evidence; it does not re-execute the tests, certify a production APK, or prove physical device behavior.

Runs offline with Python 3.10 or later. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
