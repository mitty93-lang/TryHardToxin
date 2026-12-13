# Release and distribution

1. Run unit, negative-path, CLI integration and actual AVD tests; preserve logs. Run Galaxy A series / One UI device tests on Samsung Remote Test Lab or authorized physical hardware for claims about Samsung-specific behavior.
2. Build release APK using Android Studio/Gradle; use an offline-maintained publisher keystore, verify `apksigner verify --verbose --print-certs`, publish SHA-256 and signer fingerprint. Never distribute CI debug keys as production identities.
3. Generate source archive and signed checksum manifest, publish via canonical GitHub release. Re-download each public artifact and verify exact bytes. Do not upload personal reports.
4. Mirror only to providers that permit software binaries, have stable public downloads and permit publisher uploads. Public anonymous downloads are distinct from anonymous uploads. No provider has been verified here to guarantee permanent hosting; no mirror is marked active without a successful upload and independent download/hash verification. A mirror directory should link canonical source, publisher signature, and verified mirrors, not silently substitute artifacts.
5. Repeat qualification for each release. Reject a release where a required test fails or has not been run. No production-readiness claim until actual device and release-signing gates pass.

Canonical destination: https://github.com/mitty93-lang/TryHardToxin
