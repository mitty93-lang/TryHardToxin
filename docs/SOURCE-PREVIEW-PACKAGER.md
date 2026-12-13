# Source Preview Packager

Use this tool to rebuild a TryHardToxin source ZIP from an extracted source preview or a release-staging tree. It reads only files named in the source manifest, checks each exact SHA-256, then creates a new ZIP with consistent file order, date and permissions. Unlisted files, including local notes, reports, credentials and cached builds, are not copied.

```sh
python tools/build_source_preview.py /path/to/extracted-preview rebuilt.zip
```

The destination must not already exist. The command prints a SHA-256, byte size, source file count and compression-library runtime. Compare its SHA-256 with the published receipt, obtained separately from the archive. The packaging rule uses sorted paths, the same timestamp and permission bits, and ZIP DEFLATE at level 9. For bit-for-bit comparisons across systems, use the verified compression runtime. This release reproduced a real previous GitHub ZIP with zlib 1.3.2.

The tool rejects malformed manifests, case-colliding and unsafe paths, symlinked inputs, and digest mismatches. A matching source archive does not sign, build, install or certify a production APK. No network connection or extra package is required. Python 3.10 or later.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
