# Source Integrity Hardening

**In plain language.** TryHardToxin's built-in source verifier now rejects ambiguous file lists and checks only ordinary files inside the checkout. Run it when you receive a source preview or want to verify a local checkout before qualification. It lists any declared source file whose bytes do not match.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

The existing host qualification stage still calls the same local checker:

```sh
python tools/source_integrity.py
```

It validates the SHA-256 manifest before touching declared members. Duplicate JSON keys, case aliases, file/directory aliases, Windows reserved paths, links and unportable paths are rejected. Regular files are streamed under per-file and whole-check byte limits, with checks for an unstable read. Exit 0 means all declared bytes match; exit 2 means a declared file failed or the manifest could not be read. This verifies the manifest's declared set only, not arbitrary unlisted local files. Anchor the manifest to a separately verified source ZIP or canonical commit before relying on the result.

Use `--root` to check a separate extracted folder and `--manifest-sha256` with an independently trusted digest. Add `--json` for relative path diagnostics. See [Source Integrity Report](../source-previews/source-integrity-report/v0.1.0/README.md).

Add `--strict-tree` to a fresh extracted directory to report undeclared additions as well as hash failures. This does not traverse undeclared directories. See [Strict Source Directory](../source-previews/strict-source-directory/v0.1.0/README.md).
