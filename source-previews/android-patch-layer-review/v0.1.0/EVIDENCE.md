# Verification evidence

The source-preview CLI was replayed on digest-verified, read-only audit exports from [TryHardToxin GitHub Actions run 49102638255](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49102638255). All nine baseline jobs passed. Evidence artifact IDs: API 35 `16671810626`, API 36 `16671118938`, API 37.2 `16671492996`. Only results from the worked example policy are shown here.

- API 35 and 36: system and vendor reported dates were below the illustrative 2026-10-01 floors; boot date unverified.
- API 37.2: system and vendor reported dates met the illustrative floors; boot date unverified.

These are separate checks of reported dates. The reported boot field was missing from these exports; other layers were not used to fill it in. No private audit files are included, and the package contains no APK.
