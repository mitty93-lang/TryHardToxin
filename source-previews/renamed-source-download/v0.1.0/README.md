# Renamed Source Download v0.1.0

**In plain language.** When a browser saves a second copy of a ZIP with `(1)` in the filename, verify it where it landed. Add `--accept-local-filename` to the existing source receipt command and give `--archive` the actual local file path.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

The option changes only the local filename check. It still verifies the official file name recorded in the checksums, the artifact commit, ZIP digest and size, every member hash and the embedded manifest. See the [download instructions](../../../docs/RELEASE.md#download-and-verify-source) and the [actual replay](EVIDENCE.md).
