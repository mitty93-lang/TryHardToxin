# Preview Rebuild Check v0.1.0

Use this offline tool to see whether your machine reproduces a downloaded source preview byte for byte. Provide the saved ZIP and its independently trusted SHA-256. The tool checks the archive, rebuilds it in a temporary directory, reports both hashes and the local compression runtime, then removes its work files. It does not run the archived code.

```sh
python tools/reproduce_source_preview.py downloaded.zip --expect-sha256 HASH
```

Exit 0 means the archive rebuilt exactly, 1 means the source verified but the rebuilt archive bytes differed, and 2 means verification could not finish. Compare local zlib with the release receipt when investigating a DEFLATE mismatch. No APK is produced or qualified.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
