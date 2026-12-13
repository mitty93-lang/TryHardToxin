# Offline APK release verification

TryHardToxin's release verifier can check a local APK without installing it or connecting to a device. Use a trusted copy of Android SDK Build Tools `apksigner` and obtain the expected APK SHA-256 and certificate SHA-256 fingerprint independently from a verified publisher release record. A checksum identifies the release bytes. Signature verification plus an exact fingerprint match checks that those bytes are signed by the expected signer set. The verifier cannot establish the publisher's identity from an APK's own certificate alone.

```sh
python tools/verify_release.py release.apk "$PUBLISHED_APK_SHA256" \
    --apk-signer-sha256 "$PUBLISHED_SIGNER_CERTIFICATE_SHA256"
```

Pass `--apksigner PATH` to select the installed SDK launcher explicitly. On Windows select its `apksigner.bat` path if it is not on PATH. Repeat `--apk-signer-sha256` only when the approved APK genuinely has multiple current signers. Do not add a signing-history fingerprint as an extra current signer. The verifier uses the SDK's full platform signature validation for the APK rather than deliberately narrowing its platform range.

The code checks and verifies the same private temporary copy and deletes that copy after the check. Inputs are local regular APKs up to 2 GiB. Return codes are **0** for a verified match, **1** for a hash, signature or signer-set mismatch, and **2** when verification could not be completed. Existing checksum-only workflows continue to use `python tools/verify_release.py FILE SHA256`.

A successful result is an artifact-integrity check, not a protection claim, a release approval, an anti-malware scan, or evidence that a debug identity is appropriate for production. The [release gates](RELEASE.md) still apply. This helper performs no network or physical-device operations.

Primary reference: [Android Developers: apksigner](https://developer.android.com/tools/apksigner).
