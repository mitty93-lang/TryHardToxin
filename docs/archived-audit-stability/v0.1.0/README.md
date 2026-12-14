# Archived Audit Stability v0.1.0

Verify that the observed Android settings and build properties in a saved audit-only run did not drift from its before snapshot to its after snapshot. Supply the original evidence ZIP and its SHA-256 from a separate trusted receipt. The checker returns difference counts without showing identifiers or values, opening a device connection, or extracting files.

Run `python -B tools/check_archived_audit_stability.py AUDIT.zip --sha256 HASH`. Exit 0 means no observed data drift, 1 means drift, and 2 rejects untrusted or unreadable evidence. Matching snapshots do not prove unobserved settings remained unchanged.

Actual replay of Actions run 49165007318 found no observed drift in the saved API 35, 36, and 37.2 emulator bundles. The same CLI rejected a wrong digest. Included source tests cover added, missing and changed observations. No live device or production APK was tested.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
