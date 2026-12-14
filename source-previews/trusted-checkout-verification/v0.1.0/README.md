# Trusted Checkout Verification v0.1.0

**In plain language.** Verify a downloaded source preview by its project and version. If you already have a trusted full TryHardToxin checkout, you only need the independently trusted digest of its source manifest and the ZIP, rather than finding and copying each receipt argument.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/verify_source_preview_receipt.py --trusted-checkout . --manifest-sha256 TRUSTED_MANIFEST_SHA256 --preview source-download-index 0.1.0 --archive ORIGINAL_SOURCE_PREVIEW.zip
```

Optional `--extract-to` keeps its existing no-overwrite behavior. The detached receipt verification path remains available. See [the exact qualification replay](EVIDENCE.md).
