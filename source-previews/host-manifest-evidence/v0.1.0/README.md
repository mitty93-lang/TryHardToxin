# Host Manifest Evidence v0.1.0

**In plain language.** Prove which source manifest a saved host qualification run checked. The host runner now records its optional trusted source digest in every checkpoint. A separate reviewer can require that same independently known digest when checking the saved evidence ZIP.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/verify_host_qualification.py host-evidence.zip --expect-sha256 TRUSTED_EVIDENCE_ZIP_SHA256 --expect-manifest-sha256 TRUSTED_SOURCE_MANIFEST_SHA256
```

Older reports remain usable without the new requirement. A matching anchor does not turn an incomplete run into a pass. The tool verifies the saved record and logs, not a production APK or Android device.
