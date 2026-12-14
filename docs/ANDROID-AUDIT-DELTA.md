# Android Audit Delta

Compare two snapshots from one authorized TryHardToxin audit without exposing the device or setting values. The command checks both snapshot hashes, applies the same fixed control rules to each, and reports improvements, regressions, unchanged matches, unchanged mismatches, and results that cannot be compared.

```sh
python tools/compare_audit_controls.py /path/to/audit --include-trust
```

By default, the command compares four reported hardening settings. `--include-trust` adds six reported platform controls. An explicit `--min-framework-patch YYYY-MM-DD` applies the same supplied framework patch floor to both files. A missing value on either side remains not comparable. The result lists fixed control labels, policy states and totals without reproducing raw values or identifiers.

Exit 0 means no regression or incomparable result; an unchanged mismatch may still be present. Exit 1 means a regression or unavailable comparison requires review. Exit 2 means the inputs or command are invalid; no report was produced. Hashes check that the files agree with the local receipt; they do not authenticate a device, timeline, collector, actual enforcement, or cause of a change.

Runs offline on Python 3.10 or later. Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.

For a verified single-audit ZIP, pass `--archive-sha256`. Add `--counts-only` to omit individual control rows. See [Archived Control Comparison](../source-previews/archived-control-comparison/v0.1.0/README.md).
