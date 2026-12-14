# Archived Audit Coverage v0.1.0

An Android evidence report can show no differences because a setting was missing in both snapshots. Use strict mode when you need every included setting and property to have a recorded value on both sides.

Run `python -B tools/check_archived_audit_stability.py AUDIT.zip --sha256 HASH --require-observed`. The summary separates matched snapshot stability from coverage. Strict exit 0 requires both; exit 1 identifies drift or missing values; 2 rejects unusable evidence. The legacy mode is unchanged. Coverage pertains to the recorded fields, not to unrecorded device state.

The exact archived CI run 49165007318 (APIs 35, 36, 37.2) had zero null or missing fields among the 16 settings and 26 build properties on each API. Tests prove equal missing values cannot pass strict review. This runs offline and does not inspect hardware, start an emulator, or qualify an APK.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
