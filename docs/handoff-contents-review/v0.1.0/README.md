# Handoff Contents Review v0.1.0

Before opening a copied release bundle, compare its contents with a trusted JSON inventory mapping relative filenames to SHA-256 hashes. The tool reports added, missing, and changed files without extracting or executing them.

Run `python -B docs/handoff-contents-review/v0.1.0/review.py BUNDLE.zip INVENTORY.json`. Exit 0 means all listed member bytes match; 1 identifies a difference; 2 rejects unreadable, oversized, or malformed input. The inventory must come from a separate trusted source. This does not certify an APK.

Actual replay matched all four members of the public Source Handoff Verify ZIP. Run the included test.py to check matching, changed, added, and missing cases.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
