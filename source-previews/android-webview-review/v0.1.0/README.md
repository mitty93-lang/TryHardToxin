# TryHardToxin: Android WebView Provider Review v0.1.0

A local, read-only checker for reported Android WebView provider and update readiness. It distinguishes the active provider from the preferred provider, cross-checks versions in two observations, and compares the corroborated version code with the floor you supply. Output omits app and device identifiers.

## Start here

Extract the [source ZIP](../TryHardToxin-webview-provider-review-v0.1.0-source-preview.zip) and use Python 3.10+ with one authorized audit folder:

```sh
python tools/review_webview.py /path/to/audit --allow-provider PROVIDER.PACKAGE=MIN_VERSION_CODE
```

Use your trusted package and numeric version policy. See the [command and interpretation guide](../../../docs/WEBVIEW-PROVIDER-REVIEW.md) for scope and exit codes.

## Verified

Against the same illustrative floor, the actual offline command matched verified Android API 36 and 37.2 emulator audits and marked the API 35 provider version below the example minimum. All three supplied corroborating service and inventory evidence; this is not an assessment of which builds are vulnerable. See [source evidence](EVIDENCE.md).

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. [MIT license](../../../LICENSE). Source preview only; no production APK or device changes.
