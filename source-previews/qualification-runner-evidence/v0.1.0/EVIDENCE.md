# Verification

Replayed the public GitHub attempt 1 jobs export for run 49332051650 and commit 09722bee6f05b53327d2cfd44026a3c577c04a4f. Eight jobs succeeded. The remaining macOS host job (151803625363) was cancelled, with runner ID 0 and no recorded steps. The tool returned review and classified this as no runner or steps recorded. The job record does not establish why it was cancelled. Tests verify that missing metadata is distinct from explicit empty evidence, step and runner details are not copied into reports, and a different commit is rejected.
