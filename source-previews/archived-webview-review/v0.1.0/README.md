# Archived WebView Review v0.1.0

**In plain language.** Review the WebView provider recorded in a saved Android audit. The tool checks whether the provider is allowed by your policy, whether the package inventory corroborates its version, and whether it was prepared when recorded. Open a trusted evidence ZIP directly, without extracting it or contacting the device.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/review_webview.py emulator-evidence.zip --archive-sha256 TRUSTED_ZIP_SHA256 --allow-provider PACKAGE=MIN_VERSION_CODE
```

Set your organization’s actual provider and version floor. The command reports statuses and reasons, without raw package versions or device identifiers. Saved folder mode remains available. This checks archived reported state, not software provenance or update availability. See [the recorded qualification replay](EVIDENCE.md).
