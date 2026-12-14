# Patch Floor Transitions v0.1.0

**In plain language.** See whether reported system, vendor and boot patches crossed your policy floor between two saved snapshots from the same completed audit. Add `--compare-before` to the existing Android patch-layer review command. It works on both audited folders and ZIPs with a trusted hash.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

Output contains policy states, not observed patch dates or device identifiers. Missing or tampered before data cannot silently become an unchanged result. Exit status still describes the final state. See the [command guide](../../../docs/PATCH-LAYER-REVIEW.md) and [archived replay](EVIDENCE.md).
