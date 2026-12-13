# Verification evidence

The offline CLI rechecked three actual evidence archives from [TryHardToxin qualification workflow 49116946957](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49116946957). All nine baseline jobs passed. Artifact IDs were API 35 `16677278332`, API 36 `16677665791`, and API 37.2 `16677581862`. All three matched their separately recorded archive hashes, exact API labels, required emulator checks, and common debug app and test APK digests.

Regression tests separately verify rejection of an altered outer digest, another minor API, a missing check, a split APK identity, missing API scope, and duplicate API scope. No unprocessed CI logs, host identifiers, APKs or credentials are in this source release.
