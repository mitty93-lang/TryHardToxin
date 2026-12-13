# TryHardToxin: Android hardening review

This MIT-licensed source preview contains TryHardToxin source at 3955017e4fa94b9a248b730480b802db0512d2e2. The offline reporter compares authorized audit exports against existing Android hardening settings, distinguishes unavailable evidence from an actual mismatch, and omits device identifiers. It does not connect to phones or change settings.

- [Download source ZIP](TryHardToxin-hardening-review-source-preview.zip)
- [Usage and return codes](../../docs/HARDENING-REVIEW.md)
- SHA-256: `fc5a022f4253e9da980fbbc0b70e5aee2f8b2614aacfec96b5d643f7c03e7729`

**Verification:** 107 Python tests passed from extracted source, with 69 checked source digests. The checker ran on archived, checksum-verified [emulator evidence](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49093126789) for APIs 35, 36 and 37.2. For each debug image, ten reviewed controls yielded three matches, three mismatches, and four unverified values. These observations do not establish Samsung or production-device behavior. No APK or signing material is included.
