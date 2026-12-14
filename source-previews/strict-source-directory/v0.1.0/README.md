# Strict Source Directory v0.1.0

**In plain language.** Make sure a fresh source extraction contains only the declared files and directories. A normal hash check can pass even when a stray file was added later. The strict check finds unexpected paths as well, without reading those extra files.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python -B tools/source_integrity.py --root EXTRACTED_SOURCE --manifest-sha256 TRUSTED_MANIFEST_SHA256 --strict-tree --json
```

Run this before running or editing the extracted source. Worktrees can have legitimate undeclared files such as Git metadata and compiled caches, so strict mode is explicit. Unexpected directories are listed once and are not traversed. See [the exact replay](EVIDENCE.md).
