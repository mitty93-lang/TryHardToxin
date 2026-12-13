# Android Audit Findings Replay

**In plain language.** Check that an archived TryHardToxin audit's findings can be reproduced from the saved observation data. Give it the original three emulator audit archives and the trusted GitHub metadata. The tool checks whether the saved snapshots were identical before and after the read-only audit and whether each saved finding is recreated. It reports only aggregate counts and match statuses.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Use the original [GitHub Actions run artifact listing](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts) for one independently selected main commit and exact run. The CLI verifies each API archive's metadata, digest and nested manifest before replaying the existing deterministic assessment function against the saved final snapshot. It compares every recorded finding, including detail, without printing those values. Only audit-only captures with no external intelligence inputs are supported. No captured command is run during replay.

```sh
python tools/replay_android_audit_findings.py \
  --metadata artifacts.json --run-id 49165007318 --head-sha 96d797ef8baed2b80efd324bf98840dfbca56dca \
  --bundle 35 emulator-evidence-35.zip --bundle 36 emulator-evidence-36.zip \
  --bundle 37.2 emulator-evidence-37.2.zip
```

Exit 0 means exact emulator evidence, before/after bytes, and recomputed findings match. Exit 1 means the evidence was readable but needs review. Exit 2 means it could not be verified. This checks a recorded audit and the checked-in assessment rules, not a device or the presence of a compromise.
