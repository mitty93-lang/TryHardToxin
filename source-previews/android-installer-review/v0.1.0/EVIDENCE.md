# Installer review v0.1.0: source and test evidence

## Device evidence

Prior baseline [qualification run 49094783058](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49094783058) passed all nine jobs at `0649955e61fad4d9c636bb4097a83eedcba46f42`. The three artifact archives were re-downloaded and verified against their GitHub SHA-256 metadata. The candidate's actual command used each archive's audit and manifest, and returned exit 1 with two unverified installer entries and no package names on each API. This is a correct review decision, not a policy pass.

| Android API | Artifact ID | Downloaded archive SHA-256 |
| --- | ---: | --- |
| 35 | 16668565329 | `020301cfda7e0f98f5102df9a2a59cd94e0d6a791eeb5eb21cd819a822ff3214` |
| 36 | 16667588692 | `83eef22f7d01d4638c90e63a5b57609624f26e166f509e121e4de37f136dabe4` |
| 37.2 | 16667274897 | `60fd21071ad3517630e46f24303c029bc7e884bb550129ea720b06bab49ee422` |

Regression exercises cover approved, missing and mismatched installer names, exact package matching, opted-in local detail, empty listing, duplicate or malformed rows, source clipping, visibility loss and changed report bytes. The new CI invocation runs after the existing read-only AVD audit; no prior qualification requirement is waived. No new production APK or OEM hardware result is claimed.

## Checked references

- [Android InstallSourceInfo](https://developer.android.com/reference/android/content/pm/InstallSourceInfo) distinguishes the installer of record from other installation roles and permits unavailable metadata; the checker does not treat a recorded installer as a signature or historical source claim.
- The [December 2026 AOSP Android Security Bulletin](https://source.android.com/docs/security/bulletin/2026/2026-12-01), published December 7, lists patch-level applicability. That is a separate firmware and OEM maintenance track; neither an approved nor an unreported installer proves any bulletin outcome.
- [Samsung Mobile Security Updates](https://security.samsungmobile.com/securityUpdate.smsb) and [eligible update scope](https://security.samsungmobile.com/workScope.smsb) are authoritative starting points for device-specific follow-up. A model name without exact build, region and carrier evidence does not establish OTA eligibility.
- [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), [NIST NVD](https://nvd.nist.gov/vuln/search), and [MITRE Mobile ATT&CK](https://attack.mitre.org/matrices/mobile/) provide separate public prioritization and classification metadata. No vulnerability applicability, exploit or threat-actor attribution is inferred from this release's package records.

Requirements advanced: THT-R05, THT-R06, THT-R09. Existing traceability, APK signing and exact hardware release policies are preserved.
