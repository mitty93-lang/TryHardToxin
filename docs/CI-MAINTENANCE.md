# Preventative CI maintenance

Maintain an independent operational track alongside every defensive R&D cycle. Review latest push and scheduled workflows, failed steps, diagnostic artifacts, SDK inventories, dependency warnings, artifact integrity and evidence continuity. Diagnose the actual cause before editing; preserve earlier test results. Repair the smallest affected component and rerun the complete qualification scope. Retry transient infrastructure operations only within bounded budgets; never suppress failing assertions or alter security checks to turn CI green. Track unresolved dependencies and keep independent jobs running.

## Incident 49076082907

- Host Windows, Linux and macOS, JVM and APK compilation passed; aggregate evidence job completed.
- API 35 AVD artifact 16659958439 reported `Unknown AVD name` and missing `.ini` in the emulator registry. API 36 also exited at emulator startup; its exact startup diagnostic has not been independently inspected yet. AVD creation and launch now share an explicit disposable registry, with existence and visibility checks and direct diagnostic logging.
- API 37.2 official SDK inventory includes `system-images;android-37.2;google_apis_ps16k;x86_64` and the Play Store ps16k variant. The previous selector omitted both. Accept exact-API 16 KB variants without treating beta or other APIs as equivalent.
- Node 20 action deprecation is tracked for compatibility review; upgrade actions through tested, official releases, not arbitrary version bumps.

Repairs require a subsequent actual CI run before closure. The maintenance track cannot certify product or release qualification.
