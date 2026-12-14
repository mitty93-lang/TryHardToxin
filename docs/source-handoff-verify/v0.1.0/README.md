# Source Handoff Verify v0.1.0

After copying release files to an offline machine, check them against a SHA-256 list obtained through a separate trusted channel. This tool reports which expected files match, changed, or are missing. It never executes or unpacks them.

Run `python -B docs/source-handoff-verify/v0.1.0/check.py TRANSFER_ROOT SHA256SUMS`. Use standard `sha256sum` text rows (lowercase hex, two spaces, relative path). Exit 0 means all rows match; 1 means at least one expected file is missing or changed; 2 means verification could not run. The list is an input, not proof of who published it. Extra files are not inspected.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
