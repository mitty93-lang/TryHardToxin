# Source Preview Registry Verify

**In plain language.** Check the packages in a full TryHardToxin checkout before mirroring its release history. The tool verifies each supported preview against its anchored receipt, archive bytes and checksum row. It lists older packages separately so they do not get mistaken for verified modern previews.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/verify_source_preview_registry.py --root /path/to/full-checkout \
  --expect-manifest-sha256 TRUSTED_SOURCE_MANIFEST_SHA256
```

Provide the SHA-256 of `SOURCE-SHA256.json` from a separately trusted revision. A full checkout is necessary: extracted preview ZIPs intentionally omit historical archives. The verifier rejects untracked or changing receipts and reports missing/mismatched packages or checksum records. Exit 0 means supported records matched. Exit 1 needs review; exit 2 means the anchored inputs could not be verified. Unbound legacy packages do not gain the newer assurance and need independent review before reuse. Nothing is downloaded or executed.
