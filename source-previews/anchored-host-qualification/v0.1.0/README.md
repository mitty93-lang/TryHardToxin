# Anchored Host Qualification v0.1.0

**In plain language.** Check an extracted source tree against a manifest digest you obtained independently before running the host suite. The command refuses to start if a file is missing, changed or undeclared. The final integrity stage checks the same digest again.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python -B tools/qualification.py --out ../host-evidence --manifest-sha256 TRUSTED_MANIFEST_SHA256
```

Use a trusted copy of the runner and a fresh source-only extraction. Keep the evidence directory outside the checked source tree. The ordinary no-anchor host command is unchanged. This is not Android hardware or production APK qualification.
