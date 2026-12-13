# TryHardToxin: Android installer review v0.1.0

Offline tooling for checking the installer of record of third-party apps in one authorized Android audit. The tool compares exact package IDs to an operator-supplied policy, distinguishes missing evidence from a policy mismatch, and omits app names unless explicitly asked. It makes no device changes.

**TryHardToxin is an MIT-licensed source preview.** This release includes no APK or signing material. Production Android signing and Samsung physical-device qualification remain separate.

## Use it

Extract the [source ZIP](../TryHardToxin-installer-review-v0.1.0-source-preview.zip) and follow the [offline reviewer instructions](../../../docs/INSTALLER-REVIEW.md). Run Python 3.10+ with an authorized audit folder and an exact installer ID you approve.

```sh
python tools/review_installers.py /path/to/audit --allow-installer YOUR.APP_STORE_PACKAGE
```

## What was verified

The reviewer ran against checksum-verified Android API 35, 36 and 37.2 audit artifacts from [qualification run 49094783058](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49094783058). It found two third-party apps per debug image, both with no installer of record. It returned review on all three and emitted only aggregate counts. This does not claim any installation method or sign-off for those apps. See [evidence and references](EVIDENCE.md) for exact artifact identities, source checks and applicability context.

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Existing [MIT terms](../../../LICENSE) apply.
