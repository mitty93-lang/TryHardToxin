# Archived Control Comparison v0.1.0

**In plain language.** Review whether Android hardening settings improved, regressed, or stayed the same in two saved snapshots. Give the existing comparison command an audit ZIP and an independently trusted digest. Add `--counts-only` to get a summary without individual control names.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/compare_audit_controls.py emulator-evidence.zip --archive-sha256 TRUSTED_ARCHIVE_SHA256 --counts-only
```

The command verifies the entire ZIP and its snapshot manifests without extracting or executing it. Existing directory inputs still work. See [replay evidence](EVIDENCE.md).
