# Source Preview Receipt Verify

**In plain language.** Before redistributing a TryHardToxin preview, check that you have the right ZIP for the published receipt. Give the tool the receipt, the checksum file, the package, and the receipt hash and artifact commit you independently verified. It detects a mismatched file, incorrect byte count, wrong version, or altered source manifest without running the preview.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Keep the original ZIP basename. Choose the expected artifact commit from the verified release link. Obtain the expected receipt SHA-256 separately from a reviewed canonical index revision; do not derive trust from the same untrusted download. The checks bind a single GNU-style SHA-256 row, the version and canonical archive filename, transport hash and byte size, scope marker, file count, internal manifest digest and each declared source file's hash. Older receipt-free previews are outside this format.

```sh
python tools/verify_source_preview_receipt.py \
  --receipt source-previews/private-safe-audit-batch/v0.1.0/receipt.json \
  --receipt-sha256 cc4a3a2e812fc53d1b5f60a75fe8367d2c7610d0d31f0c6791d9dcbe2ab33231 \
  --expected-commit 050c4443dc44261b766b2370a27378d7a1202c59 \
  --checksums source-previews/private-safe-audit-batch/SHA256SUMS \
  --archive source-previews/private-safe-audit-batch/TryHardToxin-private-safe-audit-batch-v0.1.0-source-preview.zip
```

The historical receipt is pinned to the [reviewed index commit](https://github.com/mitty93-lang/TryHardToxin/blob/4b29387a15b3e633c1fe62a6a1ba81c96405558f/source-previews/private-safe-audit-batch/v0.1.0/receipt.json). Exit 0 prints a verified receipt summary. Exit 2 means the supplied files do not verify and no summary is emitted. This command checks the distribution record and source bytes. It does not execute, install, sign or certify an APK.
