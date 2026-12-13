# WebView review: source and qualification evidence

[Previous qualification run 49100034116](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49100034116) passed all nine jobs for baseline commit `ac31dbb995ab07a61972329ce201be8b3f388140`. The prior network policy reporter also passed its CI execution check on each target. The three baseline artifact archives were re-downloaded and their published byte digests matched before the archived audits were used.

| Android API | Artifact ID | Verified archive SHA-256 | New reviewer outcome |
| --- | ---: | --- | --- |
| 35 | 16670328138 | `829fbb22076363304f4086c47f193119688969f35cd835d7e6c1224c48352977` | 2 matches; 1 below-floor observation |
| 36 | 16670258492 | `64c9f07e2446e481a80453a0161039f28a15b14655b0fe07355ec0bc2a19f57a` | 3 matches |
| 37.2 | 16670277442 | `d506eb0bf369be5b42bd8ed6eacb52213e7d7f7809959ed1931fe25af6f0be8d` | 3 matches |

The comparison floor for these controlled debug-image replays was version code 694313738 for the selected provider. That number is an example chosen to exercise outcomes; it is not a current Android security recommendation or firmware requirement. Each run used the actual CLI and local manifest-protected audit, and disclosed no observed identifiers. There were no phone, network or emulator writes in the replay. Candidate CI exercises the same report on the existing read-only exact-API audit path.

Primary sources: the [Android WebView API](https://developer.android.com/reference/android/webkit/WebView), [AOSP service implementation](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/webkit/WebViewUpdateServiceImpl2.java), and the [December 2026 Android Security Bulletin](https://source.android.com/docs/security/bulletin/2026/2026-12-01). Android's official platform bulletin and [Samsung's model-specific update scope](https://security.samsungmobile.com/workScope.smsb) form separate remediation evidence: a reported WebView version is not an OS patch or OEM eligibility claim.

Requirements advanced: THT-R04, THT-R05, THT-R09. No production signer, Samsung hardware qualification, or exploitability determination is part of this source preview.
