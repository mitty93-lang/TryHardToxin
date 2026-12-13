# Verification evidence

The exact CLI was replayed against three artifact downloads from [TryHardToxin qualification workflow 49109172596](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49109172596), which passed all nine jobs. The full archives were verified against their independently recorded SHA-256 before replay.

Artifact IDs: Android API 35 `16674142931`, API 36 `16674536348`, and API 37.2 `16673773846`. Each produced 16 available observations and 32 finding classifications: four reported passes, four reported not configured, 21 needing review and three unverified. Each total reconciled with the reported counts. No audit contents, identifiers, or exact source values were included. The initial actual replay exposed that findings use a JSON wrapper; both the CLI and regression fixture now match that format.
