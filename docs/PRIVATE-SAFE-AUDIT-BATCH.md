# Private-Safe Audit Batch

**In plain language.** Summarize a set of saved TryHardToxin audit ZIPs for a review or handoff. Give it the original files and independently trusted hashes. The tool returns aggregate counts without extracting reports or printing device identifiers, package names, paths, report text or archive hashes.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Supply one `--archive ORIGINAL.zip TRUSTED_SHA256` argument pair per archive. Keep each expected hash from an independent record, for example the [GitHub Actions artifact listing](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts). The CLI verifies original archive bytes and nested audit manifest closure, rejects duplicate archive digests, and aggregates only the fixed observation and finding categories already used by the single-folder privacy digest. Archive contents are never extracted or executed.

```sh
python tools/audit_privacy_batch.py \
  --archive emulator-evidence-35.zip 608239cf0313dcdc3d48c40278e903ca51d3f1bd3dbd93167bd475ddbd6946d9 \
  --archive emulator-evidence-36.zip 50a762d38321110204413ac4be952525d4bf960336acd6ed16f0b238446ba74c \
  --archive emulator-evidence-37.2.zip aa1c35556cfed6cb93cde28344baf2aead112c39c0e5866b73fc03b89b5e8b37
```

The sample uses original emulator artifacts from [canonical run 49123622104](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49123622104). Exit 0 means the validated batch was summarized; exit 2 means the complete batch could not be verified and no count output is emitted. The counts pool records; they do not count distinct physical devices or establish that a status is secure. Release only the audience-approved counts. Raw reports are not part of the source preview.
