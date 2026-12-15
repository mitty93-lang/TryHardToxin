# TryHardToxin Update Assurance: qualification candidate

Base source 6077aee47b1dc0fc5bda7265ad61d94213067e0f. Apply the included CI patch and place the analyzer and its tests in their recorded paths. Creator: Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

The existing disposable-Android qualification runner invokes the actual public companion analysis against its freshly generated read-only audit directory. It hashes the manifest in that runner, binds the report to the independently read emulator fingerprint, and requires that all five layers remain unresolved without trusted OEM applicability. The runner's pass is a successful evidence review, never successful update or recovery.

Offline reproduction against exact original CI run 49165007318 completed on API 35, 36 and 37.2. Each two-day-old export was accepted for review, and each wrong-fingerprint and stale replay was rejected. Seven CLI tests cover exact benign policy structure, wrong scope, stale policy, corrupt source/hash, malformed and missing input. No raw captures or credentials are in this ZIP. The hosted checklist still needs a real exact commit with the new gate; normal hardware/OTA qualification and Google Play system update date remain unverified.

The archived image reconciliation from v0.2.0 remains separate: matching official SDK catalogue and one hosted Android fingerprint identifies an emulator image only; it cannot establish a phone firmware floor.

## Hosted staging

This qualification branch contains public-source test staging only. A passing disposable-emulator gate does not establish OEM patch applicability or authorize a release.
