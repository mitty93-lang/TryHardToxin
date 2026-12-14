# Required Archived Audit Observations v0.1.0

Require named Android settings or build properties even when they are missing from both sides of a saved audit. Supply a trusted JSON file such as `{"settings":[],"properties":["ro.build.version.security_patch"]}`.

Run `python -B tools/check_archived_audit_stability.py AUDIT.zip --sha256 HASH --required-observations REQUIRED.json`. Exit 0 requires stable and complete observed coverage, 1 means observed drift or incomplete coverage, and 2 means invalid evidence. Omitted fields cannot satisfy the requirement. Output contains aggregate counts rather than raw device values.

The exact API 35 saved audit passed with the standard patch property required and failed when a deliberately absent property was required. No device connection, live transfer, or production qualification was performed.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
