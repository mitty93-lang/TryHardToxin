# Requirements Documentation Parity

**In plain language.** Make sure the project’s human-readable requirements page lists exactly what the machine-readable ledger tracks. The checker flags missing links and wording or status drift. This helps contributors reach the right implementation files and prevents an outdated requirements page from looking complete.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

The existing host qualification invokes the normal traceability command, now with an additional parity check against `docs/REQUIREMENTS.md`. The checker compares stable requirement IDs, titles, requirement and acceptance wording, planning status, and the exact set of repository-local trace paths. Existing traceability still verifies that declared files exist, independently of whether the Markdown links show them. Standalone diagnostics:

```sh
python tools/check_requirements_parity.py
python tools/check_requirements.py
```

Exit 0 means the compared documents match. Exit 2 means one or more sections, fields, paths, or input formats need review. The checker recognizes the repository's fixed requirements headings and inline trace-link format; it does not execute links or evaluate arbitrary Markdown. Document parity is not functional qualification.
