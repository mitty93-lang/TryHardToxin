# Workflow Step Parity v0.1.0

**In plain language.** Compare what two finished CI runs actually recorded. Give this checker the two saved job lists and independent run IDs. It identifies added, missing or renamed jobs and steps, and results that changed even when both runs had the same number of jobs.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/check_workflow_step_parity.py prior-jobs.json current-jobs.json \
  --prior-run 49220341864 --current-run 49221395031
```

Supply complete job lists from the same workflow and matching attempt numbers. When the supplied format omits an attempt field, the supplied attempt number is assumed and is not independently verified. The checker does not access GitHub, authenticate an export, inspect logs, measure duration, or establish build identity. It reports differences for review; see the [real comparison](EVIDENCE.md).
