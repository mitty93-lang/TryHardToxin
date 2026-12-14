# Verified Source Unpack v0.1.0

**In plain language.** Verify a downloaded TryHardToxin source ZIP and unpack it in one command. The existing receipt command now accepts `--extract-to` and writes files only after verifying the receipt, ZIP, manifest and each file hash. It refuses to overwrite an existing folder.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Use the [download and verification recipe](../../../docs/RELEASE.md#download-and-verify-source). Omit `--extract-to` to verify without writing. Use a new directory under a parent you control. An I/O failure during writing can leave partial output; choose a different new directory after resolving the cause. The command never executes any unpacked source or interacts with a device.
