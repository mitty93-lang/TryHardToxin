# Preview Catalogue Comparison v0.1.0

Use this before mirroring a new source-preview index. Give the command two offline repository checkouts and the independently trusted SHA-256 of each checkout's SOURCE-SHA256.json. It verifies modern ZIP receipts and reports additions, removals, and changes to already published package paths or bytes.

```sh
python tools/compare_source_preview_catalogues.py older newer \
  --before-manifest-sha256 BEFORE --after-manifest-sha256 AFTER
```

Exit 0 means earlier modern bindings were preserved, 1 means one changed or disappeared, and 2 means the comparison could not be verified. Legacy receipts are counted separately. This comparison covers archive bindings, not commit chronology, release-copy text, or production APKs.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
