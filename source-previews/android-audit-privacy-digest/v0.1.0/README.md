# TryHardToxin: Android Audit Privacy Digest v0.1.0

Create a small support summary without handing over your raw Android log. The digest verifies two audit input hashes and shares only counts of available checks and categories of findings.

Get the [source ZIP](../TryHardToxin-audit-privacy-digest-v0.1.0-source-preview.zip), then run from the unpacked source:

```sh
python tools/audit_privacy_digest.py /path/to/authorized-audit > audit-summary.json
```

See the [usage guide](../../../docs/AUDIT-PRIVACY-DIGEST.md) and [verified replay](EVIDENCE.md).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. [MIT license](../../../LICENSE). Source preview; no production APK.
