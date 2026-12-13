# Android Audit Privacy Digest

Send a support team a count-only summary instead of attaching your raw Android audit. The tool checks the local SHA-256 receipt for `after.json` and `findings.json`, then emits fixed JSON count fields. It does not export device metadata, app and service names, network settings, free text, timestamps, paths, or receipt values.

```sh
python tools/audit_privacy_digest.py /path/to/authorized-audit > audit-summary.json
```

The command reads files only, needs Python 3.10 or later, and connects to no devices or network services. Exit 0 means the digest was produced. Exit 2 means the audit cannot be verified; no digest is emitted. If you redirect output as shown, check the exit status before forwarding the file.

Observation counts show whether observations were available. Findings group established review statuses into counts; unspecified or unknown status values are never copied into output. The counts are triage information, not proof of health or anonymity. They still reveal the number and type of findings. Keep originals private and share the digest only with the intended audience.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.
