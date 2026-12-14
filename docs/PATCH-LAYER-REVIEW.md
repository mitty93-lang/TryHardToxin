# Android Partition Patch Policy Review

Use this source tool to compare the system, vendor, and boot layers reported in an authorized Android audit with minimum dates your organization sets. Check these separately after an update: a newer system date does not fill in a missing boot date. The offline command reads the audit folder, verifies its SHA-256 receipt, and prints result counts without reporting device identifiers or observed patch dates.

```sh
python tools/review_patch_layers.py /path/to/audit --as-of 2026-12-13 --floor system=2026-10-01 --floor vendor=2026-10-01 --floor boot=2026-10-01
```

Replace the illustrative dates with your effective policy. Repeat `--floor` for each layer you need; a layer not requested is not evaluated. Exit 0 means all requested reported values met their floor. Exit 1 indicates one or more dates below their floors, unverified, future-dated, or conflicting. Exit 2 means invalid command input, unverifiable files, or missing audit structure. A missing boot property stays unverified. Matching a reported date is not attestation, an update-availability determination, or a vulnerability assessment. The receipt checks local byte consistency, not who collected the files.

The system and boot layers use the respective recorded build properties. Vendor reads the documented `ro.vendor.build.version.security_patch` or the legacy property captured by TryHardToxin; two valid disagreeing dates produce a conflict. A malformed nonempty alias does not silently pass.

Sources: [AOSP patch levels and version binding](https://source.android.com/docs/security/features/keystore/version-binding), [AOSP AVB version metadata](https://source.android.com/docs/core/architecture/bootloader/version-info-avb), and [Android Security Bulletin December 2026](https://source.android.com/docs/security/bulletin/2026/2026-12-01).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT license.

For a saved single-audit evidence ZIP, pass its independently trusted digest with `--archive-sha256`. This verifies the full saved receipt and reads only the requested audit data without extraction. See [the source release](../source-previews/archived-patch-layer-review/v0.1.0/README.md).

Add `--compare-before` to report policy-state transitions using the anchored before and after snapshots from one completed audit. The exit status describes the final state; no observed dates are exposed. See [Patch Floor Transitions](../source-previews/patch-floor-transitions/v0.1.0/README.md).

Use `--policy-file policy.json` instead of explicit date flags to repeat the same saved rules. See [the policy format and exact replay](../source-previews/saved-patch-policy/v0.1.0/README.md).
