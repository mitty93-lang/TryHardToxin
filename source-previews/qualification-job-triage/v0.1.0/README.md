# Qualification Job Triage v0.1.0

**In plain language.** See which required qualification jobs passed, are still running, never appeared in the saved report, or need a retry. Use this job-only review when the aggregate evidence files are still being prepared or a run was interrupted.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/audit_qualification_delivery.py --run run.json --jobs jobs.json --run-id EXPECTED_RUN_ID --jobs-only
```

The command reads saved metadata only and never starts a rerun itself. A complete job roster is not verification of artifact bytes, commit identity, or a production release. Omit `--jobs-only` and supply the existing full audit arguments to verify artifact delivery. See [the actual retry replay](EVIDENCE.md).
