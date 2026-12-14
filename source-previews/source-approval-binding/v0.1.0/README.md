# Source Approval Binding v0.1.0

**In plain language.** Keep a reviewed source change list tied to the exact old and new ZIPs it was written for. The same files can be modified in two different candidate releases; a path-list match alone cannot distinguish them.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Use the existing source change auditor with a schema-2 approval file: include the original `added`, `removed` and `modified` lists plus `base_sha256` and `candidate_sha256`. The tool compares those two digests with the independently trusted and verified archive arguments. The report marks whether an approval was archive-bound. Older schema-1 files retain path-only behavior and are explicitly marked unbound. See [measured replay](EVIDENCE.md).
