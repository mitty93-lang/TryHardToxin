# Android Evidence Bundle Verification

Before using or forwarding an Android CI evidence ZIP, verify that it is the original archive and that its audit files agree with the receipts inside. This command reads locally, inspects the archive without unpacking it, and reports counts only. It is intended for reviewers, device support teams, and release maintainers sharing authorized evidence.

```sh
python tools/verify_evidence_bundle.py path/to/emulator-evidence.zip --sha256 TRUSTED_SHA256_HEX
```

Supply the ZIP's SHA-256 from a trusted independent source, such as the GitHub Actions artifact record for the intended commit. Remove the record's `sha256:` prefix. Computing the expected digest from the same untrusted ZIP checks neither its origin nor its identity. Exit 0 means the supplied archive matched and each recorded audit folder covered the exact files present; exit 2 means it could not be verified. Archive identity covers top-level logs; their ZIP integrity is also checked. This does not certify the health, configuration, or truthfulness of the Android device, and it does not verify a production APK.

Archive contract: one or more `audit/<run>/` entries with a duplicate-free `manifest.sha256.json` and required before, after, and findings JSON. Unexpected nested paths, duplicates, unsafe member types, encryption, missing or unlisted audit files, unsupported compression, and over-limit packages are rejected. Limits: 128 MiB archive, 256 MiB uncompressed, 32 MiB per member, 64 KiB per manifest, and at most 256 members. Reports omit member paths and evidence contents. No device, network connection, or extraction is required.

Source format: [GitHub Actions artifact metadata](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts), [Python ZIP reader](https://docs.python.org/3/library/zipfile.html). Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
