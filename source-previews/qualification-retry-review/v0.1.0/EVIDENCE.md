# Verification

The live GitHub job exports for exact run 49326141410 at commit 57388721ad7d2d1a6b8341c0a6a248aaf876ba2c showed a cancelled macOS host job without recorded steps in attempt 1. When attempt 2 still listed that job as queued, the tool returned review and named macOS as outstanding. It did not infer that the retry recovered. Regression cases cover a reported recovery, missing or failed retry, and mismatched or incomplete job records.
