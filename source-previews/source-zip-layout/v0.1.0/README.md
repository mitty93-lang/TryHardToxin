# Source ZIP Layout v0.1.0

**In plain language.** Check that a saved TryHardToxin source ZIP uses the release format you expected: exact pinned bytes, sorted portable filenames, fixed dates, ordinary file permissions and the declared compression mode. Use it to detect changes introduced by an archiver or mirror before redistributing files.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/check_source_zip_layout.py source.zip --mode deflate --sha256 TRUSTED_DIGEST
```

Choose `--mode stored` for a stored-mode archive. The command verifies the SHA-256 before reading ZIP metadata; it neither extracts nor runs files. It checks manifest membership and digest syntax. Use Source Preview Registry Verify separately to validate every individual file's digest. See [the actual replay](EVIDENCE.md).
