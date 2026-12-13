# TryHardToxin: Source Preview Packager v0.1.0

Rebuild a software source ZIP and compare it with the download it came from. The packager copies only files listed in the source manifest and refuses to create a ZIP when a declared file is missing or changed.

Get the [source ZIP](../TryHardToxin-source-preview-packager-v0.1.0-source-preview.zip), unpack the code, then point the command at an extracted preview or staged source tree:

```sh
python tools/build_source_preview.py /path/to/extracted-preview rebuilt.zip
```

See the [usage guide](../../../docs/SOURCE-PREVIEW-PACKAGER.md) and [byte-for-byte verification evidence](EVIDENCE.md).

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. [MIT license](../../../LICENSE). Source preview; no production APK.
