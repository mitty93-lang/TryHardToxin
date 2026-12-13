# TryHardToxin: Android Evidence Bundle Verification v0.1.0

Check the Android audit ZIP someone sent you before relying on it. The tool compares the whole ZIP with a trusted SHA-256 fingerprint and then verifies that the audits inside are complete and unchanged. It never extracts files or connects to a device.

Get the [source ZIP](../TryHardToxin-evidence-bundle-verifier-v0.1.0-source-preview.zip), unpack the software with Python 3.10 or later, and keep the evidence ZIP itself intact:

```sh
python tools/verify_evidence_bundle.py path/to/emulator-evidence.zip --sha256 TRUSTED_SHA256_HEX
```

Use the [command and interpretation guide](../../../docs/EVIDENCE-BUNDLE-VERIFICATION.md) and see [verification evidence](EVIDENCE.md).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. [MIT license](../../../LICENSE). Source preview; no production APK.
