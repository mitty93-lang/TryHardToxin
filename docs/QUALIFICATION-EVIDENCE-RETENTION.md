# Qualification Evidence Retention Review

**In plain language.** Find out whether GitHub's recorded expiration times cover the date you need Android qualification evidence. Give the tool an independently trusted artifact list, your review deadline and any extra time needed to preserve records. It names the files you need to preserve early without downloading or deleting them.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Use the complete canonical [GitHub Actions artifact listing](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts). This contract covers host, JVM, exact emulator, compiled debug and aggregate qualification artifact records. The tool checks each required record's identity, repository, exact run, exact main commit, and strictly ordered UTC timestamps. The preservation buffer is measured from the requested review deadline; files expiring at the deadline are treated as expiring too soon.

```sh
python tools/review_qualification_retention.py \
  --metadata artifacts.json --run-id 49158320380 --head-sha f9a4a1c7f98fe7a4599aa355275c0f7d74a0ecb9 \
  --as-of 2026-12-13T20:41:00Z --review-until 2026-12-20T20:41:00Z --buffer-hours 24
```

Exit 0 means the records show all expected artifacts retained after both deadline and buffer; 1 means one or more records need review; 2 means the inputs could not be verified. These are dates recorded in the trusted listing, not a guarantee that bytes are still downloadable. Preserve the original listing and independently verify any archive you retrieve.
