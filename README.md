<div align="center">
  <img src="site/mark.svg" width="112" alt="TryHardToxin shield">
  <h1>TryHardToxin</h1>
  <p><strong>Update. Harden. Verify.</strong></p>
  <p>Open-source Android security maintenance by Synthicsoft Labs LLC.</p>
  <p><a href="#quick-start">Get started</a> · <a href="#android-app">Android app</a> · <a href="docs/SECURITY.md">Security model</a> · <a href="docs/QUALIFICATION.md">Test evidence</a> · <a href="site/index.html">Project presentation</a></p>
  <p><img alt="License MIT" src="https://img.shields.io/badge/license-MIT-006c65"> <img alt="Version 0.5.1" src="https://img.shields.io/badge/version-0.5.1-172b32"> <img alt="Source preview" src="https://img.shields.io/badge/qualification-source%20preview-e6a23c"></p>
</div>

## Your phone. Your security.

TryHardToxin runs a launch-triggered defensive maintenance transaction, verifies each supported change, and records unresolved attack surfaces separately. Use a USB companion on Windows, Linux or macOS, or the native Android dashboard without a PC. No root, application account, API key, paid tier or background telemetry.

| Capability | USB companion | Native Android |
|---|---|---|
| OS, vendor firmware, modem, bootloader | OEM workflow; validated Pixel full OTA adapter | OEM update settings |
| Google Play system updates / Mainline | Guided updates; APEX inventory | Security settings |
| Play Store, Galaxy Store, other apps | Trusted store guidance; inventory | Store shortcuts and guidance |
| CVE and exploited-vulnerability research | Official feeds, candidate patch gaps, KEV overlap | Official advisory links and reported patch reference |
| Security settings | Four reversible settings with readback and journal | Local audit and security settings |
| Boot verification, SELinux, privileged access | Reported state and evidence | Limited by Android app permissions |
| Automatic OS updates | OEM workflow | Supported device-owner automatic policy |
| Evidence | Local JSON, SHA-256 manifest | Shareable local summary |

## Quick start

1. Back up the phone. Install Python 3.10+ and [Google Android Platform Tools](https://developer.android.com/tools/releases/platform-tools). Put ADB on PATH or unpack Platform Tools next to the program. Install your OEM USB driver if required.
2. Connect your own phone by USB. Enable USB debugging temporarily and approve the computer's RSA fingerprint on the phone. Do not enable wireless debugging.
3. From the extracted folder, run:

```powershell
.\Run-TryHardToxin.ps1
```

Or on any Python-compatible host:

```sh
python tryhardtoxin.py
```

The default `auto` command applies four verified, reversible settings without per-step prompts after authorized USB setup. It refuses ambiguous devices, unverified boot state and existing management. It records unresolved firmware, app and integrity findings; it does not silently install firmware. For manual OEM update workflows, use `maintain` or `ota`. `maintain` obtains public security intelligence, gathers evidence, guides update screens and offers reversible changes. Review reports for unknown or potential patch gaps. `finish` opens debugging settings; revoke authorizations and disable debugging on the phone. It is not silently disabled by the tool.

Other commands:

```sh
python tryhardtoxin.py sync --months 12
python tryhardtoxin.py harden
python tryhardtoxin.py rollback --journal reports/RUN/changes.json
python tryhardtoxin.py screen --screen vpn
```

For supported Google Pixel models only, obtain a stable full OTA and independently published SHA-256 from [Google](https://developers.google.com/android/ota). After backup, use `python tryhardtoxin.py ota --ota-file FILE.zip --sha256 SHA256`. Stock recovery must validate the OEM signature, and a newer matching build and locked boot state must be reported after reboot. Never use an OTA from an unverified mirror. Samsung owners use their device's updater or official [Smart Switch](https://www.samsung.com/us/support/owners/app/smart-switch); there is no generic Odin or cross-region flashing adapter.

## Android app

The native Java app uses the Android SDK without third-party runtime libraries. Open `android/` in Android Studio, install SDK 35 and JDK 17, or use Gradle 8.11.1:

```sh
gradle -p android assembleDebug
adb install android/app/build/outputs/apk/debug/app-debug.apk
```

The debug APK is for testing only. Public distribution requires a verified release build signed with a maintained publisher key. There is no signed installable production APK in this source preview. The consumer app works independently of a computer once installed. On first launch and periodically via JobScheduler, an existing authorized device-owner deployment applies automatic OTA policy if unset, enforces app verification, restricts untrusted installers where supported, and disables debugging features. The owner is provisioned separately, not acquired by the app. Personal mode performs local audit. Pause stops future cycles without removing existing protection; the app does not attempt to provision an owner or bypass Android security. It deliberately preserves preexisting administrator policies.

## Threat-informed engineering

The companion checks reported verified boot state, build and patch identity, SELinux, encryption, debugging, update settings, accessibility and notification access, app overlays, unknown-source installers, app/ APEX inventories, device management, VPN, DNS and proxy. These correspond to prior defensive concerns about update interference, persistent privileged components, overlays, redirected network traffic and unauthorized remote access. The tool does not diagnose an implant from those indicators alone.

Sources: [Android Security Bulletins](https://source.android.com/docs/security/bulletin/asb-overview), [Pixel updates](https://source.android.com/docs/security/bulletin/pixel), [Samsung Mobile Security](https://security.samsungmobile.com/securityUpdate.smsb), [Samsung update scope](https://security.samsungmobile.com/workScope.smsb), [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), [MITRE Mobile ATT&CK](https://attack.mitre.org/matrices/mobile/), [Android Enterprise update policy](https://developer.android.com/work/dpc/system-updates).

## Threat catalog and drift monitoring

The 24-family defensive catalog links boot, kernel, vendor firmware, application, network, access and update risks to available evidence and supported responses. Each autonomous run emits `threat-coverage.json` and `public-threat-index.json`, a deduplicated metadata index of official advisory CVEs, CISA KEV overlap and explicitly Android-scoped MITRE techniques and software. The feed metadata is inert and has no exploit procedures or binaries. `python tryhardtoxin.py catalog` prints the baseline catalog offline. `drift.json` compares local observations across maintenance runs without silently accepting sensitive setting changes or patch/package regressions. A catalog entry or CVE candidate is not a verified fix. Managed deployments also restrict new user creation and user credential configuration; existing credentials are preserved and these restrictions can affect legitimate configuration workflows.

## Qualification & release

- `python -m unittest discover -s tests -v` runs synthetic stateful USB tests; they do not stand in for hardware.
- `python tools/avd.py --sdk /path/to/sdk --software` provisions a fresh official Android 17 QPR2 AVD and runs a read-only audit (requires access to Google SDK servers and license acceptance).
- `.github/workflows/qualification.yml` defines multi-OS tests, APK compilation and Android 17 emulator instrumentation. CI is not claimed to have run until results exist.
- See [qualification evidence](docs/QUALIFICATION.md), [release policy](docs/RELEASE.md), and [security boundaries](docs/SECURITY.md).

**Release channel: source preview.** OEM/carrier support governs the newest compatible firmware. No app can guarantee every known vulnerability is fixed or every attack prevented; unsupported devices need migration to supported hardware. Never unlock the bootloader, bypass update signatures, disable verified boot, force an incompatible update or erase data as part of this workflow.

MIT licensed · Synthicsoft Labs LLC · [Official repository](https://github.com/mitty93-lang/TryHardToxin) · [Synthicsoft Labs](https://synthicsoftlabs.com/)

## Catalog-driven acceptance (0.5.1)

`python acceptance.py` produces the 24-family defensive acceptance specification. `python acceptance.py --triage "public advisory title"` provides an inert Naive Bayes triage suggestion; it is a tiny unvalidated model, not an exploit generator or CVE applicability decision. `python acceptance.py --ledger evidence.json --build SHA256` checks that every case has an unambiguous evidence record for the same build and each required environment. A complete ledger is not release approval: artifacts must be independently checked, and applicable OEM/hardware tests, signed release and independent security review remain required. No claim of universal threat neutralization. See [acceptance protocol](docs/ACCEPTANCE.md).

## Continuous qualification

The [engineering protocol](docs/ENGINEERING.md) defines independent qualification tracks, repeatable infrastructure recovery, retained evidence, and catalog-driven iteration. Run `python tools/qualification.py` to execute all independent host checks. CI builds a test APK separately from emulator qualification and runs exact Android API 35, 36 and 37.2 tracks without canceling sibling jobs. The qualification summary records each track independently.

## Production engineering commitment

Working end-to-end protection, not placeholder or mock functionality. The [binding engineering standard](docs/ENGINEERING.md#binding-production-engineering-standard) requires real platform qualification, applicable OEM hardware evidence, and verified signed installable releases. Development fixtures provide supplementary regression checks only.
