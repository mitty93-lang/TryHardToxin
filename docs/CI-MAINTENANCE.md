# Preventative CI maintenance

Maintain an independent operational track alongside every defensive R&D cycle. Review latest push and scheduled workflows, failed steps, diagnostic artifacts, SDK inventories, dependency warnings, artifact integrity and evidence continuity. Diagnose the actual cause before editing; preserve earlier test results. Repair the smallest affected component and rerun the complete qualification scope. Retry transient infrastructure operations only within bounded budgets; never suppress failing assertions or alter security checks to turn CI green. Track unresolved dependencies and keep independent jobs running.

## Incident 49076082907

- Host Windows, Linux and macOS, JVM and APK compilation passed; aggregate evidence job completed.
- API 35 AVD artifact 16659958439 reported `Unknown AVD name` and missing `.ini` in the emulator registry. API 36 artifact 16660237242 independently confirms the same missing AVD registry and unknown AVD name. AVD creation and launch now share an explicit disposable registry, with existence and visibility checks and direct diagnostic logging.
- API 37.2 official SDK inventory includes `system-images;android-37.2;google_apis_ps16k;x86_64` and the Play Store ps16k variant. The previous selector omitted both. Accept exact-API 16 KB variants without treating beta or other APIs as equivalent.
- Node 20 action deprecation is tracked for compatibility review; upgrade actions through tested, official releases, not arbitrary version bumps.

Repairs require a subsequent actual CI run before closure. The maintenance track cannot certify product or release qualification.

## Incident 49076466641 — exact runtime SDK verification

The previous AVD registry repairs are verified on API 35 and 36. API 37.2 also successfully booted the official ps16k image; its job stopped before instrumentation because the obsolete minor-SDK property was empty. AOSP Android 37 reads the full SDK version from [ro.build.version.sdk_full](https://android.googlesource.com/platform/prebuilts/fullsdk/sources/+/refs/heads/androidx-main/android-37.0/android/os/Build.java). Query and validate the actual full runtime version, with legacy minor-property fallback only when the full property is absent. Contradictory, missing minor-scope or mismatched evidence remains incomplete. Added regression coverage for these cases. No changes to the live badge or success criteria. The new workflow must execute before this incident can be closed.

## Verified retest 49076805223

The [qualification run](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49076805223) completed successfully for baseline commit `7e186da2ae640b1961ce2954a93b26dce143fdfd`. All three independently downloaded emulator-result archives matched their artifact digests. They identified the same debug APK digest, reported boot, installation, instrumentation and audit passes, and recorded independent API 35, 36.0 and 37.2 scopes. API 37.2 used the official ps16k Google APIs image. This closes the recorded full-SDK detection issue for that debug baseline; it does not qualify Samsung hardware, a production signer, or this subsequent host-tool source change in CI.
