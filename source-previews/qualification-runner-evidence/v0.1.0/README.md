# Qualification Runner Evidence v0.1.0

Use this when a CI job ends before you can tell whether tests started. Provide a saved GitHub job-list response for a single attempt and the exact run ID, commit, and attempt number. The offline report separates recorded step failures, cancelled steps, and jobs without recorded runner or step evidence. It does not infer the cause of a cancellation or expose runner names or step text.

```sh
python tools/review_qualification_runner.py attempt-jobs.json --run-id RUN --commit COMMIT --attempt 1
```

Exit 0 means every job in this attempt export reports success, 1 identifies jobs that need review, and 2 rejects invalid or mismatched input. A successful partial retry export does not prove that the whole workflow succeeded. Use GitHub's exact workflow conclusion separately.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
