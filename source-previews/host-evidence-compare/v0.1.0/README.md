# Host Evidence Comparison v0.1.0

After retrying a source-preview host check, use this offline command to see which stages changed. Provide both evidence ZIPs, their independently trusted SHA-256 hashes, and the trusted source manifest hash common to both runs.

```sh
python tools/compare_host_qualification.py before.zip after.zip \
  --before-sha256 BEFORE --after-sha256 AFTER --manifest-sha256 SOURCE
```

Replace the placeholders with 64-character hashes. Exit 0 means the second archive shows all required host stages passed, 1 means those stages need review, and 2 means verification rejected the comparison. The output does not include log text or infer timestamps, computer identity, or production eligibility. The command does not extract archives.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
