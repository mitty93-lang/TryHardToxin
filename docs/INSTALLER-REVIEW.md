# Review Android installer-of-record evidence

TryHardToxin can compare third-party package installer metadata in one completed authorized audit against an exact allowlist supplied by the operator. Use this when reviewing whether reported app installation pathways correspond to those approved for a device or organization. The reviewer never connects to a phone, installs an app, or removes anything.

```sh
python tools/review_installers.py /path/to/audit --allow-installer YOUR.APP_STORE_PACKAGE
```

Replace the example token with the locally approved exact package ID. Repeat `--allow-installer` to accept multiple installers. The default result is aggregate counts with no app names. Add `--include-app-names` only for private local review; those results include the package and reported installer. Keep them with the audit and do not attach them to public issues.

The input folder must have `after.json` and `manifest.sha256.json` from an authorized TryHardToxin audit or maintenance run. The checker validates the local export hash before reading Android's third-party package listing. A failed command, incomplete or possibly truncated output, malformed or duplicate rows, and a digest mismatch stop review rather than produce reassuring counts.

| Result | Meaning |
| --- | --- |
| `approved_installer` | Android reports an installer of record whose exact package ID is on the supplied list. |
| `installer_not_approved` | An installer is recorded but was not listed. Review it with the owner. |
| `installer_unverified` | Android reports no installer of record. Do not infer the installation method or whether the app is trustworthy. |

Exit **0** means the reported rows match or no third-party apps were reported; JSON distinguishes those outcomes. Exit **1** means further review is needed. Exit **2** means evidence or policy could not be processed. A local checksum binds the report bytes but does not authenticate their origin. The [Android API reference](https://developer.android.com/reference/android/content/pm/InstallSourceInfo) distinguishes the installer of record from the initiating package and documents that installer metadata can be absent or updated. The result is not code signing, install history, malware detection or evidence that a device is free of compromise.

Android emulator CI runs the reviewer on a real read-only audit, using an explicit example installer package for comparison. Correctly reporting unknown installers is a check of the reviewer, not a passing verdict for those apps. No existing emulator, device or release gate is relaxed.

**Scope:** THT-R05 defensive app inventory; THT-R06 evidence for privileged-app hypotheses; THT-R09 build-specific defensive acceptance. Existing [security boundaries](SECURITY.md) and [production release gates](RELEASE.md) apply.

For a saved single-audit ZIP, provide `--archive-sha256` with its independently trusted digest. ZIP mode always omits package names. See [Archived Installer Review](../source-previews/archived-installer-review/v0.1.0/README.md).
