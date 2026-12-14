# Host Test Parity qualification

Verified the three official host archives from [Qualification run 49177643438](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49177643438) at main 0718d5c9f68cce6894113c640c486edd152b898a. Archive SHA-256 digests:

- Ubuntu: `b0a0d4dd7f7556a4a220cef95fff479e90e4ebcde05c6d4c59ba8acfc74bf721`
- Windows: `bbf41d05d5df04eae2836c87f32d382694f43c087176ef9b957785ee2555ec38`
- macOS: `dbaab092d904e401dbf867a30e3c72051cea9b6e7598b839d431e4e1c64ebe05`

All three reported the same 354 test IDs and outcomes. Roster SHA-256 `a110fd59e5fc4bbced1f3da86e285e1c303067a09b5bd01a7f8b8fd0e75d5ed0`; zero missing, extra or changed results. Eight regression tests also exercise line endings, mismatched counts or outcomes, missing/extra IDs, duplicate records, failed summaries and repeated host labels. This verifies saved evidence, not hardware or production installation.

Prior CI regression: Windows host job in run 49220837351 wrote a fixture README with Windows-default CP1252. The repository format is UTF-8. This release writes the fixture explicitly as UTF-8, preserving the checker and immutable prior source preview. Prior official failure archive SHA-256: `eaa2757dddd6bcb7652c6f65a1c6f505f3ded70a60b4ad8dd29dd11d64bd3167`.
