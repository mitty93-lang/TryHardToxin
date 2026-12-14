# JVM Policy Evidence Verify v0.1.0

**In plain language.** Review saved evidence from the Java policy tests without trusting a green badge alone. Give the command the evidence ZIP, its SHA-256 from a trusted Actions listing, and the assertion count required by the corresponding test revision. It tells you how many checks the saved run recorded and whether the compiler wrote diagnostics, without running the archive.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/verify_jvm_policy_evidence.py jvm-evidence.zip \
  --sha256 45f5495bb58653dc828c3cacd05f691c6ae23effb923818694fc86e2c4668a65 \
  --expected-tests 13
```

The example arguments apply to [the pinned evidence](EVIDENCE.md). Use the independently retrieved digest and assertion count for other runs. The verifier bounds the archive and member sizes, accepts only two regular log entries, matches an exact Java policy-test success record, and rejects compiler failure markers. It returns JSON on match, including individual log digests; exit 2 means the evidence did not pass. Compiler output is reported as present or empty and is not reproduced. This source preview does not assess emulator, device or production APK qualification.
