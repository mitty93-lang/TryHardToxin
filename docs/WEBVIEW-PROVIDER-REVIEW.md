# Verify an Android WebView provider against local policy

This tool reads one authorized TryHardToxin audit folder. It checks the active WebView provider against a locally approved package and minimum Android version code, reconciles provider evidence between the WebView service and package manager, and reports service preparation status. It does not connect to a phone, fetch updates, load a WebView, or change app settings.

```sh
python tools/review_webview.py /path/to/audit --allow-provider PROVIDER.PACKAGE=MIN_VERSION_CODE
```

Replace the example fields with the exact package and trusted minimum version code for that package. Repeat `--allow-provider` for alternatives. Do not reuse one provider's version code as another provider's threshold; obtain the intended identifier from your approved distribution channel. This command compares integer Android version codes, not marketing version names, update dates, or CVE lists.

The local audit manifest must match `after.json`. The reviewer checks the **current** provider separately from Android's preferred provider, then corroborates the current package's reported version with the WebView service and full package inventory. A duplicate or disagreement does not get full credit. Missing or clipped evidence fails closed to review. Readiness reflects the service's reported preparation state and is not successful rendering, signature verification, proof of an effective patch, or proof the device is unmodified.

Exit **0** means the three reported checks match the operator's policy. Exit **1** requires review, including absent or conflicting evidence. Exit **2** means the requested policy or audit could not be processed. Output contains fixed control states and reason codes, not device, package, or version identifiers.

[Android's WebView API reference](https://developer.android.com/reference/android/webkit/WebView#getCurrentWebViewPackage()) describes the current WebView package, and the [AOSP implementation](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/webkit/WebViewUpdateServiceImpl2.java) distinguishes provider selection and reported preparation. Existing [security boundaries](SECURITY.md) and [release gates](RELEASE.md) apply. Scope: THT-R04, THT-R05, THT-R09.

To review a trusted saved single-audit ZIP directly, add `--archive-sha256`. See [Archived WebView Review](../source-previews/archived-webview-review/v0.1.0/README.md).
