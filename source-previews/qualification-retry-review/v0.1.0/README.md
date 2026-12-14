# Qualification Retry Review v0.1.0

Use this after rerunning failed GitHub qualification jobs. Save the job lists for the original and second attempts, then compare them offline with the exact run ID and commit. The report separates jobs that recovered, prior successes retained without a rerun, and jobs needing review.

```sh
python tools/review_qualification_retry.py original.json retry.json --run-id RUN --commit COMMIT
```

Use original GitHub job-list JSON from the two attempt-specific responses, not a combined list. Exit 0 means the resulting roster shows success, 1 means at least one job remains unresolved or regressed, and 2 means the inputs do not match. The roster does not independently verify the workflow conclusion, artifact bytes, or production APKs. No network calls are made by the tool.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
