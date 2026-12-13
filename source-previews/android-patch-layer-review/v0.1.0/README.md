# TryHardToxin: Android Partition Patch Policy Review v0.1.0

Compare the patch dates reported by the system, vendor, and boot layers of an Android device with separate minimum dates. Designed for device owners and support teams checking authorized audits after an OS update. No device connection or network access is required.

Extract the [source ZIP](../TryHardToxin-patch-layer-review-v0.1.0-source-preview.zip). With Python 3.10 or later:

```sh
python tools/review_patch_layers.py /path/to/audit --as-of 2026-12-13 --floor system=2026-10-01 --floor vendor=2026-10-01 --floor boot=2026-10-01
```

The example dates illustrate how to set policy; use your organization's dates. See the [interpretation guide](../../../docs/PATCH-LAYER-REVIEW.md) and [verification evidence](EVIDENCE.md).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. [MIT license](../../../LICENSE). Source preview; no production APK.
