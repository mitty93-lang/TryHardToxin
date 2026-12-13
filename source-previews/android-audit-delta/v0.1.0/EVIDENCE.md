# Verification evidence

The exact CLI ran on three digest-verified Android emulator artifacts from [GitHub Actions run 49115284314](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49115284314), whose nine jobs passed: API 35 artifact `16676792612`, API 36 artifact `16676996965`, and API 37.2 artifact `16676986936`.

Each read-only archive contained byte-identical before and after files. With the same 10 controls selected, all three replays correctly found zero improvements and regressions, three unchanged matches, three unchanged mismatches, and four incomparable controls. Fixture-driven tests separately covered actual comparison logic for improved, regressed, unchanged, missing, and tampered inputs. These tests do not establish that a physical device or production APK was qualified.
