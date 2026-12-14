# Archived Installer Review v0.1.0

**In plain language.** Check how many recorded third-party apps were installed by an approved installer, another installer, or an installer the evidence could not verify. Give the existing tool a saved audit ZIP and its independently trusted digest. The archive path only reports counts.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/review_installers.py emulator-evidence.zip --archive-sha256 TRUSTED_ZIP_SHA256 --allow-installer APPROVED_PACKAGE
```

Choose your actual approved installer list. The tool does not infer that an app is malicious from an unverified installer. It neither contacts a device nor inspects or installs APKs. See [the actual replay](EVIDENCE.md).
