# Historical source preview replay

Compared both exact publicly downloaded TryHardToxin ZIPs from the prior release receipts. The baseline package declared 141 files and the candidate 147. All 288 source member digests verified against their own manifests before comparison. The intended delta matched six additions, four modifications and zero removals. The included approved-example JSON records the exact names; archive metadata and the derived manifest are excluded from the path diff.

Regression fixtures verify unknown members, traversal names, duplicate and case-alias members, a file that aliases another member's parent, wrong member/ZIP checksums, missing reviewed changes and changes without approval. No APK or raw device report is included.
