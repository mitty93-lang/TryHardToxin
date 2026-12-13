# Network policy review: source and qualification evidence

The [previous qualification run](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49099302927) passed all nine exact jobs for baseline commit `3077cd050f5019d797b373d0e6307df696ccac73`. The candidate CLI reprocessed the manifest-verified audit from each baseline artifact; every comparison returned review with two unverified observations and no private values.

| Android API | Artifact ID | SHA-256 verified |
| --- | ---: | --- |
| 35 | 16669923029 | `91a3296c6cc85200c9c1151aaa1f5bdc05c4a4f882a09d129e6afc952fcb25c9` |
| 36 | 16669823524 | `a380b9755aa20bc4bf2d19be4dcf094e27655f313c4211dbdda1e9d21132e692` |
| 37.2 | 16670121385 | `4dddc48cd751380837fb6f98f6aa539c5faafe42ddfaefed9863bb83b6cb8483` |

Fixtures additionally test affirmative matches, disagreement, reported PAC, absent data, invalid endpoints, IPv6 normalization, failed checksum, and CLI redaction. The candidate emulator workflow runs this report after the existing read-only audit. It does not infer secure network behavior from a reported setting.

## Primary references and applicability

- [Android Open Source Project Settings.java](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/java/android/provider/Settings.java): verified names for legacy direct proxy, current direct proxy, global PAC, Private DNS mode and Private DNS specifier.
- [AOSP December 2026 Android Security Bulletin](https://source.android.com/docs/security/bulletin/2026/2026-12-01), published December 7: OS patch guidance is separate from recorded network settings. No vulnerability verdict is inferred.
- [Samsung update announcements](https://security.samsungmobile.com/securityUpdate.smsb) and [Samsung update scope](https://security.samsungmobile.com/workScope.smsb): exact OEM build, variant, region and carrier remain necessary for device-specific update guidance.

Requirements advanced: THT-R05, THT-R06, THT-R09. This software operates on the owner-approved local export only. No phone mutation, interception or production signing was performed.
