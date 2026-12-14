# Archived Patch Layer Review v0.1.0

**In plain language.** Review the dates already recorded for system, vendor and boot patches without unpacking a saved Android evidence ZIP. Supply the audit ZIP's independently trusted SHA-256 and the minimum dates in your own policy. Output gives the result of each requested check without disclosing device identifiers or recorded dates.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/review_patch_layers.py emulator-evidence.zip --archive-sha256 TRUSTED_ZIP_SHA256 --as-of 2026-12-14 --floor system=2026-10-01 --floor vendor=2026-10-01 --floor boot=2026-10-01
```

This reuses the original directory-mode command and reads a single, authenticated completed audit without extraction. A missing date remains unverified. It does not determine whether an update is available, connect to a device or verify OEM hardware. See [the actual archived replays](EVIDENCE.md).
