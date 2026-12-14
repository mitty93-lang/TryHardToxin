# Qualification Delivery Audit

**In plain language.** Before sharing qualification results, check whether a green build actually recorded each promised test and uploaded its evidence. Provide the saved workflow, job and artifact lists plus the original summary ZIP. The tool identifies missing, expired or contradictory records without contacting GitHub or an Android device.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Obtain the canonical [workflow run](https://docs.github.com/en/rest/actions/workflow-runs), complete [job listing](https://docs.github.com/en/rest/actions/workflow-jobs) and complete [artifact listing](https://docs.github.com/en/rest/actions/artifacts) independently. Preserve the run, job and artifact fields exactly, merge all pages, and retain original `total_count` when supplied. Inspect only the chosen canonical repository, main commit and workflow; use one consistent listing for the intended attempt. If a source omits `total_count`, completion of pagination is the operator's responsibility. Supply the unmodified `qualification-summary` ZIP. The digest and byte size must match that archived artifact record.

```sh
python tools/audit_qualification_delivery.py \
  --run run.json --jobs jobs.json --artifacts artifacts.json \
  --run-id 49131196624 --head-sha 8c0a5bf82da18f0611cc411d7f47dc26924d1811 \
  --summary-zip qualification-summary.zip
```

The report binds the qualification workflow and recorded artifacts to the selected run, repository and commit. It reconciles nine expected job scopes, ten artifact records and four aggregate track outcomes. Exit 0 means the recorded delivery and summary match, 1 means review is needed, and 2 means the supplied records cannot be verified. The summary ZIP is the only artifact verified byte-for-byte by this command. It does not fetch or test the other nine ZIPs; use their specific verifiers. A copied metadata file is a trust input, not a signature. This source preview does not qualify or deliver a production APK.

Use `--jobs-only` to distinguish pending, unreported and retry-candidate jobs from saved canonical run metadata. This mode does not verify artifact bytes. See [Qualification Job Triage](../source-previews/qualification-job-triage/v0.1.0/README.md).
