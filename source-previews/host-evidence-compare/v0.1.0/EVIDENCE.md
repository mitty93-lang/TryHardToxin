# Verification

The comparison reuses the host evidence verifier on both inputs. Verification checks each explicitly trusted archive hash, the shared source manifest anchor, coherent stage status, and every declared log digest. Tests exercise retry recovery, failing verification, source-anchor disagreement, and the actual CLI.

A replay of two independently packed copies of the prior anchored public host qualification returned five verified passing stages on both sides and no changes. The regression suite also covers changed stages and rejected mismatches; it publishes no raw logs.
