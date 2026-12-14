# Portable Source Preview v0.1.0

**In plain language.** Package an exact TryHardToxin source checkout on a machine with a different compression runtime. Use the new `--stored` option to keep member bytes uncompressed and avoid differences in DEFLATE output between compression runtimes. The output is larger; the ordinary compressed option remains the default.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/build_source_preview.py . portable-source.zip --stored
```

The tool checks the existing source manifest in both modes, never overwrites an existing file, and reports the actual output digest and mode. Compare hashes when using the same mode, builder revision and input bytes. The [evidence](EVIDENCE.md) shows both paths against a real release. This deliverable is a source preview, not an APK.
