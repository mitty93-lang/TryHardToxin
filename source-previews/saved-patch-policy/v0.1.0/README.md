# Saved Patch Policy v0.1.0

**In plain language.** Save the policy dates for Android patch review in a small JSON file. Reviewers can rerun the same policy without recopying dates; the result includes the policy's SHA-256 so they can tell whether they used the same file.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```json
{"schema":1,"as_of":"2026-12-14","floors":{"system":"2026-10-01","vendor":"2026-10-01","boot":"2026-10-01"}}
```

Use `--policy-file policy.json` instead of the explicit date flags. Set floors for the layers you actually want to evaluate. A policy file can be used on a saved audit folder or trusted audit ZIP, with or without `--compare-before`. This tool does not pick a policy or act on a device. See [replay evidence](EVIDENCE.md).
