# Check Android hardening after maintenance

Use this offline checker on one completed TryHardToxin audit or maintenance report. It compares the recorded state against the four existing hardening settings: app verification, verification of ADB installs, automatic updates not explicitly disabled, and wireless debugging disabled. No device connection is required for this check. The checker does not change a setting or launch an update.

```sh
python tools/check_hardening.py /path/to/report
python tools/check_hardening.py /path/to/report --include-trust --min-framework-patch YYYY-MM-DD
```

For example, first run an [authorized USB companion audit](../README.md#quick-start), then give the checker the exact timestamped folder it printed. Replace the optional patch argument with a date appropriate to your own managed-device policy. The date is a configured floor for the reported Android framework patch field; it is not an OEM applicability claim or a CVE verdict. Use `--include-trust` to separately review reported Verified Boot state, bootloader lock, build type, debuggable flag, encryption and SELinux mode. [AOSP documents](https://source.android.com/docs/security/features/verifiedboot/boot-flow) the public Verified Boot state meanings. A platform value reflects what the build reports, not hardware attestation.

Each control is **matches**, **not_matching** or **unverified**. Unavailable, malformed or unset values are unverified rather than silently treated as secure defaults. Return code **0** means every selected observed value matches; **1** means one or more findings require review; **2** means the input could not be verified. The command compares `after.json` to the digest in the same folder's manifest before reading results. A local unsigned manifest detects accidental corruption or a mismatched export; it does not authenticate a device or prevent an attacker from replacing both files.

The output omits source values, serials, fingerprints, app inventories and source paths. A redacted result is suitable for comparing control status, not for proving compliance to an external party. Review the relevant device setting on the authorized device before taking action. The [security boundaries](SECURITY.md) and [production release criteria](RELEASE.md) remain unchanged.

The Android CI audit calls this reporter after the read-only emulator audit. A review result on a debug emulator does not fail the emulator job if the checker correctly reports it; an unavailable or inconsistent report does. This does not skip any existing boot, install, instrumentation or audit check.
