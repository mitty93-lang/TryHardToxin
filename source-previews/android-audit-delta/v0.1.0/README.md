# TryHardToxin: Android Audit Delta v0.1.0

See what changed between the before and after snapshots in an Android audit. The report separates improvements from regressions and makes missing evidence visible. It shows fixed control labels and outcomes without including raw settings or device identifiers.

Get the [source ZIP](../TryHardToxin-audit-delta-v0.1.0-source-preview.zip), unpack it, and run:

```sh
python tools/compare_audit_controls.py /path/to/audit --include-trust
```

See the [command guide](../../../docs/ANDROID-AUDIT-DELTA.md) and [verified emulator replay](EVIDENCE.md).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. [MIT license](../../../LICENSE). Source preview; no production APK.
