# Host Evidence Packager v0.1.0

**In plain language.** Turn saved host qualification into one reproducible ZIP. The tool includes only the report and its declared logs, verifies them before writing, and never replaces an existing file.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/pack_host_qualification.py host-evidence host.zip --expect-manifest-sha256 TRUSTED_SOURCE_SHA256
```

Review log sensitivity before sharing: this tool packages logs without redaction. Exit 1 means a valid partial or nonpassing record was saved for review, not a qualification pass. See [the actual replay](EVIDENCE.md).
