# Source Download Index v0.1.0

**In plain language.** Find the exact ZIP, checksum and receipt together before downloading. The README now links to one public source download index, and the verification instructions use the same index. The page keeps older preview links in the original README.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

[Open the download index](../../../docs/SOURCE-PREVIEW-DOWNLOADS.md). Maintain the index from a full source checkout:

```sh
python tools/render_source_downloads.py . > docs/SOURCE-PREVIEW-DOWNLOADS.md
```

The renderer reads existing release receipts and checks that the archive and checksum paths are present. It does not download or verify their bytes; use the linked receipt verifier for that. This source-only ZIP does not include the entire older archive history.
