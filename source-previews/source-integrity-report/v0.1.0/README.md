# Source Integrity Report v0.1.0

**In plain language.** Check an extracted source folder without moving the verifier into that folder. Supply the trusted digest of the source manifest to bind the checklist itself, then request JSON if you need to retain review evidence. The report distinguishes files missing from the folder from files whose bytes changed.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/source_integrity.py --root VERIFIED_COPY --manifest-sha256 TRUSTED_MANIFEST_SHA256 --json
```

The JSON uses paths relative to the source folder. A failed anchor does not emit a verification report. Existing no-argument text checks are unchanged. See [the exact replay](EVIDENCE.md).
