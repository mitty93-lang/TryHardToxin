# Preview Download Link Check v0.1.0

**In plain language.** Verify that the source ZIP, documentation and evidence linked from the project README point to the exact revision named in each release receipt. Run this from a full checkout when reviewing a release or maintaining an archive.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/check_preview_download_links.py .
```

The checker identifies missing or duplicate receipt rows, mutable or mismatched release URLs and a latest-link that does not identify a listed release. It performs no downloads or device actions. Older releases without modern receipt metadata are outside its scope. Use Source Preview Registry Verify separately to validate file hashes. See [the actual replay](EVIDENCE.md).
