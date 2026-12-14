# Verification

The shipped main source points to checked-in legacy and modern resources and preserves allowBackup=false. The offline command verified all nine documented domains independently in each of the legacy, cloud, and Android-to-Android transfer scopes. Tests reject missing coverage and qualified resource overrides. No live device, transfer, or production-signed build was tested.

The existing manifest review flagged the two intentional backup resource pointers. This preview records a new exact manifest-policy snapshot and preserves the historic one. The updated regression accepts the new snapshot and detects transfer policy pointer drift.
