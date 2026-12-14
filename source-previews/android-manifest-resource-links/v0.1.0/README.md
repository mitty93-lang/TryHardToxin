# Android Manifest Resource Links v0.1.0

**In plain language.** Check a manifest's references to files and values in an Android source tree before building. The report shows where local references are declared and identifies framework or dependency references separately. A missing local definition produces a nonzero exit.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/check_manifest_resource_links.py android/app/src/main
```

This works on one source set and checks literal references. It does not run an app, merge resources, resolve dependencies, apply qualifier precedence, or validate an APK. See the [actual source replay](EVIDENCE.md).
