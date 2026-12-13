# Verification evidence

The verifier ran against three actual artifact downloads from [TryHardToxin qualification workflow 49105595629](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49105595629), which passed all nine jobs.

- Android API 35 artifact 16672508698: one manifest, three audit files hashed, and 11 top-level files checked.
- Android API 36 artifact 16672627202: one manifest, three audit files hashed, and 11 top-level files checked.
- Android API 37.2 artifact 16672921281: one manifest, three audit files hashed, and 11 top-level files checked.

Each ZIP matched the artifact service's separately recorded SHA-256. The release includes no private audit data or APK. Test fixtures separately exercise altered files, incorrect trusted digests, incomplete or ambiguous manifests, unsafe names or entries, and member limits.
