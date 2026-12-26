<div align="center">
  <img src="site/mark.svg" width="120" alt="TryHardToxin shield">
  <h1>TryHardToxin</h1>
  <h3>Update. Harden. Verify.</h3>
  <p><strong>Open-source Android security maintenance and threat-informed defense.</strong></p>
  <p>Built by Synthicsoft Labs LLC · Free to use · Local-first · No application subscription or API key</p>
  <p>
    <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-006c65?style=for-the-badge"></a>
    <a href="#release-status"><img alt="Engineering source previews" src="https://img.shields.io/badge/source-engineering_preview-172b32?style=for-the-badge"></a>
    <a href="https://github.com/mitty93-lang/TryHardToxin/actions"><img alt="Live qualification workflow status" src="https://github.com/mitty93-lang/TryHardToxin/actions/workflows/qualification.yml/badge.svg?branch=main"></a>
  </p>
  <p><a href="#quick-start">Quick start</a> · <a href="#what-it-addresses">Threat coverage</a> · <a href="#how-it-works">Architecture</a> · <a href="#android-app">Android app</a> · <a href="#release-status">Release status</a> · <a href="#contributing">Contribute</a> · <a href="FAILURE-LEDGER.md">Failure ledger</a></p>
</div>

---

## Start here

**Share review:** [Android Audit Share Expiry v0.1.0](docs/android-audit-share-expiry/v0.1.0/README.md) closes a pending report preview when you leave the dashboard. Open a fresh preview to share after you return.

**Saved audit privacy:** [Android Audit Focus Lock v0.1.0](docs/android-audit-focus-lock/v0.1.0/README.md) closes saved report details as soon as the dashboard loses input focus.

**Installed app privacy evidence:** [Android App Network Evidence v0.1.0](docs/android-app-network-evidence/v0.1.0/README.md) checks this app’s Internet permission on the dashboard without making a network request.

**Local audit controls:** [Android Clear Saved Audit v0.1.0](docs/android-clear-saved-audit/v0.1.0/README.md) deletes the current local audit report on confirmation without changing app settings or security policy.

**Screen privacy:** [Android Audit Screen Privacy v0.1.0](docs/android-audit-screen-privacy/v0.1.0/README.md) enables Android secure-window protection for the audit dashboard. The limited, previewed share action stays available.

**Audit privacy:** [Android Audit Share Boundary v0.1.0](docs/android-audit-share-boundary/v0.1.0/README.md) verifies the two-field share preview and Cancel path, and tells you when Android cannot open its share sheet.

**Latest native source preview:** [Android Audit Share Expiry v0.1.0](docs/android-audit-share-expiry/v0.1.0/README.md) closes a pending share review when Android pauses the dashboard. [Exact qualification](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49579234291) passed all ten tests on each of the three emulator versions. [Recent native downloads](docs/SOURCE-PREVIEW-DOWNLOADS.md#recent-native-android-previews).

**Latest source preview:** [Qualification Retry Review v0.1.0](source-previews/qualification-retry-review/v0.1.0/README.md) is a receipt-backed download for inspecting qualification attempts. The latest native preview is linked above. **No production APK is published.**

- [Source ZIPs, checksums and receipts](docs/SOURCE-PREVIEW-DOWNLOADS.md) · [Verification instructions](docs/RELEASE.md#download-and-verify-source) · [Quick start](#quick-start).
- [Requirements and roadmap](docs/REQUIREMENTS.md) and [release and qualification status](#release-status).
- [Public failure ledger](FAILURE-LEDGER.md).

**What’s verified today:** The PC companion’s read-only audit and native Android privacy controls ran on official debug emulators. The four-setting PC transaction and owner-only Android policy paths are implemented, but those emulator runs did not apply policies or qualify physical phones. See [current engineering scope and next milestone](docs/ENGINEERING.md#current-scope-and-next-milestone).

## Your phone. Your security.

TryHardToxin is a free, open-source initiative to make advanced Android security maintenance accessible to ordinary people, security-conscious professionals and authorized device administrators. It brings update assessment, security hardening, threat intelligence, configuration monitoring and evidence collection into a single project.

**The mission:** make devices harder to compromise, reduce opportunities for persistent access, and make it easier for their owners to maintain and verify effective protections as threats evolve.

There are two complementary applications: a USB-connected PC companion for Windows, Linux and macOS, and a native Android app intended to work without a computer. The companion currently automates a narrowly scoped security-configuration transaction on authorized devices; the mobile app audits personal devices and applies supported policies on already authorized Android Enterprise device-owner deployments.

> [!NOTE]
> **Current channel: engineering source previews.** Downloadable previews are source ZIPs, not APKs. Exact CI results are build-specific. For example, [run 49222204887](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49222204887) passed the host, JVM, debug build and API 35/36/37.2 emulator checks. Samsung hardware qualification and a production-signed APK release are not established.

## Why TryHardToxin exists

Android security is distributed across the operating system, manufacturer firmware, hardware components, Google Play system modules, app stores, application permissions and network settings. Staying current is not always as simple as installing a single update.

The project was inspired by the practical challenge of maintaining trustworthy devices in the face of persistent intrusion attempts, interference with updates, unexpected privileged components and suspicious network configuration changes. Those reported observations informed the defensive design; they do not by themselves identify a particular attacker or establish that a device is infected.

TryHardToxin combines that motivation with public Android security research and a continuously growing defensive catalog. Its name is a tongue-in-cheek tribute to making life difficult for would-be intruders. Its purpose is strictly protective: defend the devices people own or are authorized to administer.

## Who it's for

| Use case | How TryHardToxin helps |
| --- | --- |
| Everyday Android owners | Understand patch status, security settings and update pathways without a subscription. |
| Privacy-conscious users | Review unexpected proxy, DNS, VPN, overlay and privileged-access configurations. |
| People concerned about targeted surveillance | Identify relevant defensive checks and unresolved risks; use the findings alongside specialist security assistance. |
| IT administrators | Maintain authorized managed devices using supported Android policies and local verification. |
| Security researchers and incident responders | Collect structured observations, compare configuration drift and reproduce defensive checks in a controlled lab. |
| Open-source contributors | Extend the catalog, improve supported controls and add reproducible qualification evidence. |

## What it addresses

The project organizes defensive work around the following security layers:

| Security layer | Present capability | Engineering objective |
| --- | --- | --- |
| Boot chain and persistent implants | Reported verified boot, lock state, verity and production-build observations | Independently establish boot integrity and support verified recovery |
| Kernel, modem, chipset and vendor firmware | Build, firmware and patch inventory; applicable advisory research | Exact-model patch and mitigation verification |
| Android OS, Mainline and WebView | Patch and component inventory; official update routes | Reliable compatible updates with post-update verification |
| App installation and malware exposure | Verifier settings and managed unknown-source restrictions | Stronger trusted application lifecycle and mitigation |
| Accessibility, overlays and notification access | USB inventory and local security settings | Identify unapproved privilege changes while preserving legitimate accessibility |
| Device administration and secondary users | Ownership checks and supported managed user restrictions | Preserve authorized policy and reduce unauthorized persistence |
| Proxy, DNS, VPN and certificates | Local observations, drift checks and supported managed credential restrictions | Detect unauthorized configuration changes without disrupting approved networks |
| USB and wireless debugging | Authorized USB maintenance; supported wireless-debugging and managed debugging controls | Minimize unnecessary remote-access exposure |
| Known exploited vulnerabilities | Candidate CVE matches from public advisories and CISA KEV | Verify applicable fixes or mitigations against authoritative OEM evidence |
| Emerging and unknown threats | Defensive catalog and statistical triage | Expand coverage through verified controls and continuous research |

The catalog includes 24 initial defensive families and covers research into malware, spyware, rootkits, bootkits, advanced persistent threats (APTs), vulnerability exploitation and related techniques. Each catalog entry defines a defensive engineering objective and links to the associated implementation evidence.

## How it works

```mermaid
flowchart TD
    A["Official advisories and public threat intelligence"] --> B["Defensive catalog and applicability review"]
    B --> C["Prioritized controls and acceptance criteria"]
    C --> D["USB companion"]
    C --> E["Native Android app"]
    D --> F["Authorized device maintenance"]
    E --> F
    F --> G["Readback, local reports and drift monitoring"]
    G --> H["Regression, emulator and hardware qualification"]
    H --> I["Verified release artifacts"]
    H --> B
```

*Architecture diagram — the full engineering lifecycle, including capabilities under development.*

The companion identifies the connected phone, records its initial security state, refreshes available public intelligence, verifies supported configuration changes and produces local evidence. Device identity and authorization are checked around changes. The app uses documented Android APIs rather than acquiring hidden privileges or unlocking the bootloader.

### Choose your edition

| | USB companion | Native Android app |
| --- | --- | --- |
| Runs on | Windows, Linux, macOS with Python and ADB | Android 8.0+ build target (API 26); actual compatibility requires qualification |
| Connection | Authorized local USB | No PC required after installation |
| Hardening | Four supported reversible settings with readback and journal | Automatic policy enforcement on authorized managed devices; personal-device audit |
| OS and firmware | Guided OEM routes; supported Pixel full-OTA adapter | Official system-update settings; automatic OTA policy on managed devices |
| Intelligence | Public advisory ingestion and candidate patch gaps | Advisory links and reported patch reference |
| Evidence | Local JSON reports, drift history and SHA-256 manifest | Local audit summary and policy results |

## Quick start

### PC companion — source preview

Download the [current source archive](https://github.com/mitty93-lang/TryHardToxin/archive/refs/heads/main.zip) or clone this repository. Install [Python 3.10+](https://www.python.org/downloads/) and [Google Android Platform Tools](https://developer.android.com/tools/releases/platform-tools). Make ADB available on PATH or unpack Platform Tools into the project directory. Some Windows phones require their manufacturer's USB driver.

1. Back up the phone. Connect your own phone by USB and temporarily enable USB debugging.
2. Approve the computer's RSA fingerprint on the phone; keep wireless debugging disabled.
3. Open a terminal in the extracted project directory and choose the command for your environment.

**Windows PowerShell**

```powershell
.\Run-TryHardToxin.ps1
```

**Python — Windows, Linux or macOS**

```sh
python tryhardtoxin.py
```

The default command performs the authorized autonomous settings transaction and reports unresolved update, application and integrity findings separately. Firmware maintenance remains a separate explicit operation. To inspect a device without configuration writes, use:

```sh
python tryhardtoxin.py audit --offline
```

After maintenance, run `python tryhardtoxin.py finish`, revoke debugging authorizations on the phone, disable debugging and return USB to charging-only mode.

<details>
<summary><strong>Additional maintenance commands</strong></summary>

| Command | Purpose |
| --- | --- |
| `python tryhardtoxin.py catalog` | View the baseline defensive catalog |
| `python tryhardtoxin.py sync --months 12` | Refresh public advisory metadata |
| `python tryhardtoxin.py maintain` | Guided OEM and app update workflow |
| `python tryhardtoxin.py harden` | Explicit reversible hardening transaction |
| `python tryhardtoxin.py rollback --journal reports/RUN/changes.json` | Restore eligible settings from a specific journal |
| `python tryhardtoxin.py screen --screen vpn` | Open the device's VPN settings |

For supported Pixel models, the full-OTA adapter accepts an independently obtained official image and manufacturer-published checksum. Consult [the security model](docs/SECURITY.md) and [Google's full OTA instructions](https://developers.google.com/android/ota) first. For Samsung, use the official device updater or [Smart Switch](https://www.samsung.com/us/support/owners/app/smart-switch). Firmware compatibility depends on the exact model, region, carrier and OEM support.

</details>

## Android app

The native Java app provides a local security dashboard, update shortcuts, a shareable audit and a periodic policy engine. Its supported managed-device controls include automatic OTA policy, app verification, restrictions on untrusted installers, debugging, new users and user credential configuration. Existing administrator policies are preserved. These restrictions can affect legitimate managed-device workflows.

Personal-device mode audits and guides the user through supported Android settings. It cannot silently acquire device-owner privileges or install every app and firmware update.

**For developers and authorized test devices:** use Android Studio or JDK 17, SDK 35 and Gradle 8.11.1.

```sh
gradle -p android assembleDebug
```

```sh
adb install android/app/build/outputs/apk/debug/app-debug.apk
```

The resulting debug APK is a development artifact, not a production distribution. The project aims to deliver signed standalone APKs through the [official releases channel](https://github.com/mitty93-lang/TryHardToxin/releases) once qualified.

## Evidence and privacy

The companion keeps its reports in a local `reports/` directory. Important outputs include:

| Report | What it tells you |
| --- | --- |
| `before.json` / `after.json` | Observed security state before and after a cycle |
| `changes.json` | Journal of intended and attempted configuration changes |
| `findings.json` | Security observations and potential patch gaps |
| `autonomous-result.json` | Verified transaction status and unresolved areas |
| `drift.json` | Changes from prior observations |
| `threat-coverage.json` | Defensive catalog status |
| `public-threat-index.json` | Deduplicated public intelligence |
| `manifest.sha256.json` | Report file integrity hashes |

No application account, API key, paid tier or background telemetry is required. Online companion intelligence refreshes contact the named public sources; use `--offline` to avoid that refresh. Reports can contain sensitive device and application information. Keep them private and redact them before sharing. See [security and privacy](docs/SECURITY.md).

## Continuous defensive research

TryHardToxin treats emerging security findings as engineering inputs, not executable instructions. Public sources include [Android Security Bulletins](https://source.android.com/docs/security/bulletin/asb-overview), [Google Pixel bulletins](https://source.android.com/docs/security/bulletin/pixel), [Samsung Mobile Security](https://security.samsungmobile.com/securityUpdate.smsb), [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog), [MITRE ATT&CK for Mobile](https://attack.mitre.org/matrices/mobile/) and [Android Enterprise policy documentation](https://developer.android.com/work/dpc/system-updates).

The [continuous catalog workflow](.github/workflows/continuous-catalog.yml) refreshes public metadata. The acceptance engine links threat families to observable defensive outcomes; statistical triage helps prioritize new research. Each case is evaluated against the applicable build and environment rather than inferred from a CVE count.

**Research → Develop → Test → Analyze → Optimize → Retest → Validate → Publish → Repeat.**

Inspect the catalog and acceptance specification locally:

```sh
python acceptance.py
```

The [engineering standard](docs/ENGINEERING.md), [acceptance protocol](docs/ACCEPTANCE.md) and [qualification workflow](.github/workflows/qualification.yml) define the evidence needed for improvements and eventual production distribution.

## Release status

| Qualification track | Recorded status |
| --- | --- |
| Host testing on Windows, Linux and macOS | Passed in the [recorded CI run](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49074342484) |
| JVM policy tests | Passed in the same run; supplementary regression evidence |
| Android debug and test APK compilation | Passed in the same run |
| Actual Android emulator qualification (API 35, 36, 37.2) | Incomplete in that run |
| Samsung One UI and applicable physical-device qualification | Not established in the published evidence |
| Production APK signing and public production release | Not established |

The table is an earlier historical snapshot. Later exact emulator evidence is reported separately in the qualification ledger and Actions. Consult [GitHub Actions](https://github.com/mitty93-lang/TryHardToxin/actions) and the [qualification ledger](docs/QUALIFICATION.md) for further results.

### Published source previews

These verified source ZIPs contain no APK or signing material. They do not change the production release status above.

[Browse the indexed source ZIPs, checksums and receipts](docs/SOURCE-PREVIEW-DOWNLOADS.md), or expand the original source-preview directory below.

<details>
<summary>Expand complete historical source-preview directory</summary>

| Cycle deliverable | What you can use | Download |
| --- | --- | --- |
| [Android Policy Write Guard v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/2a5fd43bf5e54700e7b134321097e450c54608e8/source-previews/android-policy-write-guard/v0.1.0/README.md) | Recheck authorization before journaled Android policy writes | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/2a5fd43bf5e54700e7b134321097e450c54608e8/source-previews/android-policy-write-guard/TryHardToxin-android-policy-write-guard-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/2a5fd43bf5e54700e7b134321097e450c54608e8/source-previews/android-policy-write-guard/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-policy-write-guard/v0.1.0/receipt.json) |
| [Android Network Trust v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/90306d2a9cbfb2c06466e71de38659d3656d5d8b/source-previews/android-network-trust/v0.1.0/README.md) | Verify the system-only Android network trust policy | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/90306d2a9cbfb2c06466e71de38659d3656d5d8b/source-previews/android-network-trust/TryHardToxin-android-network-trust-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/90306d2a9cbfb2c06466e71de38659d3656d5d8b/source-previews/android-network-trust/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-network-trust/v0.1.0/receipt.json) |
| [Android Backup Policy v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/1869acc03ee50861561e2363c2a02c217cc8012a/source-previews/android-backup-policy/v0.1.0/README.md) | Verify explicit Android backup and transfer exclusions | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/1869acc03ee50861561e2363c2a02c217cc8012a/source-previews/android-backup-policy/TryHardToxin-android-backup-policy-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/1869acc03ee50861561e2363c2a02c217cc8012a/source-previews/android-backup-policy/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-backup-policy/v0.1.0/receipt.json) |
| [Qualification Runner Evidence v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/5a3cfccd58222539f7bb2f48f996534489eb5cf4/source-previews/qualification-runner-evidence/v0.1.0/README.md) | Classify evidence for incomplete qualification jobs | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/5a3cfccd58222539f7bb2f48f996534489eb5cf4/source-previews/qualification-runner-evidence/TryHardToxin-qualification-runner-evidence-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/5a3cfccd58222539f7bb2f48f996534489eb5cf4/source-previews/qualification-runner-evidence/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/qualification-runner-evidence/v0.1.0/receipt.json) |
| [Qualification Retry Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/e829dec8d57d7d6c8155eadf80547bf07bf64aac/source-previews/qualification-retry-review/v0.1.0/README.md) | Compare exact qualification job attempts | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/e829dec8d57d7d6c8155eadf80547bf07bf64aac/source-previews/qualification-retry-review/TryHardToxin-qualification-retry-review-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/e829dec8d57d7d6c8155eadf80547bf07bf64aac/source-previews/qualification-retry-review/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/qualification-retry-review/v0.1.0/receipt.json) |
| [Preview Checksum Export v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/fca917d077fc7243be5e00ebd68bf17fa6fe7d35/source-previews/preview-checksum-export/v0.1.0/README.md) | Export verified ZIP checksums | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/fca917d077fc7243be5e00ebd68bf17fa6fe7d35/source-previews/preview-checksum-export/TryHardToxin-preview-checksum-export-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/fca917d077fc7243be5e00ebd68bf17fa6fe7d35/source-previews/preview-checksum-export/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/preview-checksum-export/v0.1.0/receipt.json) |
| [Preview Rebuild Check v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/6a0ca8b3332515284ca4c5a5a3f87d5b5ab099b1/source-previews/preview-rebuild-check/v0.1.0/README.md) | Rebuild a verified saved ZIP | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/6a0ca8b3332515284ca4c5a5a3f87d5b5ab099b1/source-previews/preview-rebuild-check/TryHardToxin-preview-rebuild-check-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/6a0ca8b3332515284ca4c5a5a3f87d5b5ab099b1/source-previews/preview-rebuild-check/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/preview-rebuild-check/v0.1.0/receipt.json) |
| [Preview Catalogue Comparison v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/b8cea01894a5a867bfb588bcd3fd142b41b990b9/source-previews/preview-catalogue-compare/v0.1.0/README.md) | Compare verified source-preview catalogue bindings | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/b8cea01894a5a867bfb588bcd3fd142b41b990b9/source-previews/preview-catalogue-compare/TryHardToxin-preview-catalogue-compare-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/b8cea01894a5a867bfb588bcd3fd142b41b990b9/source-previews/preview-catalogue-compare/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/preview-catalogue-compare/v0.1.0/receipt.json) |
| [Host Evidence Comparison v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/d1ba7afbcf494ba62fd82283d3c8434d825c7cf2/source-previews/host-evidence-compare/v0.1.0/README.md) | Compare verified saved host qualification outcomes | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/d1ba7afbcf494ba62fd82283d3c8434d825c7cf2/source-previews/host-evidence-compare/TryHardToxin-host-evidence-compare-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/d1ba7afbcf494ba62fd82283d3c8434d825c7cf2/source-previews/host-evidence-compare/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-evidence-compare/v0.1.0/receipt.json) |
| [Host Evidence Packager v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/17438c2f1a37a05ab10928e23651fa49bc560872/source-previews/host-evidence-packager/v0.1.0/README.md) | Pack declared saved host logs into a deterministic ZIP | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/17438c2f1a37a05ab10928e23651fa49bc560872/source-previews/host-evidence-packager/TryHardToxin-host-evidence-packager-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/17438c2f1a37a05ab10928e23651fa49bc560872/source-previews/host-evidence-packager/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-evidence-packager/v0.1.0/receipt.json) |
| [Host Manifest Evidence v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/36ac7b47cd02732fd7bee120e9defa4dd82cd701/source-previews/host-manifest-evidence/v0.1.0/README.md) | Check a previous host run against the exact source manifest | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/36ac7b47cd02732fd7bee120e9defa4dd82cd701/source-previews/host-manifest-evidence/TryHardToxin-host-manifest-evidence-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/36ac7b47cd02732fd7bee120e9defa4dd82cd701/source-previews/host-manifest-evidence/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-manifest-evidence/v0.1.0/receipt.json) |
| [Anchored Host Qualification v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/c4fb50823362215ffd34d15f868731b00f1385dd/source-previews/anchored-host-qualification/v0.1.0/README.md) | Verify exact source before and after local host qualification | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/c4fb50823362215ffd34d15f868731b00f1385dd/source-previews/anchored-host-qualification/TryHardToxin-anchored-host-qualification-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/c4fb50823362215ffd34d15f868731b00f1385dd/source-previews/anchored-host-qualification/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/anchored-host-qualification/v0.1.0/receipt.json) |
| [Clean Host Qualification v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/2216c10ab8f601c9717250f80948ac1b442f2cc1/source-previews/clean-host-qualification/v0.1.0/README.md) | Run local host qualification without modifying source with bytecode | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/2216c10ab8f601c9717250f80948ac1b442f2cc1/source-previews/clean-host-qualification/TryHardToxin-clean-host-qualification-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/2216c10ab8f601c9717250f80948ac1b442f2cc1/source-previews/clean-host-qualification/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/clean-host-qualification/v0.1.0/receipt.json) |
| [Qualification Job Triage v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/ef7ff694f99354479d825134364cb05a6db17132/source-previews/qualification-job-triage/v0.1.0/README.md) | Review saved qualification job status without artifact claims | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/ef7ff694f99354479d825134364cb05a6db17132/source-previews/qualification-job-triage/TryHardToxin-qualification-job-triage-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/ef7ff694f99354479d825134364cb05a6db17132/source-previews/qualification-job-triage/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/qualification-job-triage/v0.1.0/receipt.json) |
| [Source Approval Binding v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/d0d5981cd3b2d5e076c3d8c9db0c3a870a801a43/source-previews/source-approval-binding/v0.1.0/README.md) | Bind an approved source change list to the exact ZIP pair | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/d0d5981cd3b2d5e076c3d8c9db0c3a870a801a43/source-previews/source-approval-binding/TryHardToxin-source-approval-binding-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/d0d5981cd3b2d5e076c3d8c9db0c3a870a801a43/source-previews/source-approval-binding/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-approval-binding/v0.1.0/receipt.json) |
| [Strict Source Directory v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/2013d979dfde8566383e1cbe01a7d17ea10cdda8/source-previews/strict-source-directory/v0.1.0/README.md) | Detect undeclared paths in a fresh source extraction | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/2013d979dfde8566383e1cbe01a7d17ea10cdda8/source-previews/strict-source-directory/TryHardToxin-strict-source-directory-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/2013d979dfde8566383e1cbe01a7d17ea10cdda8/source-previews/strict-source-directory/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/strict-source-directory/v0.1.0/receipt.json) |
| [Source Integrity Report v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/dd9caefbb026fefdfa5b767a9caf49d8724cf463/source-previews/source-integrity-report/v0.1.0/README.md) | Verify extracted source against an anchored manifest | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/dd9caefbb026fefdfa5b767a9caf49d8724cf463/source-previews/source-integrity-report/TryHardToxin-source-integrity-report-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/dd9caefbb026fefdfa5b767a9caf49d8724cf463/source-previews/source-integrity-report/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-integrity-report/v0.1.0/receipt.json) |
| [Archived Network Policy v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/e1188a0b48f0003ceef2dcfe11c4b0bed934510d/source-previews/archived-network-policy/v0.1.0/README.md) | Compare saved proxy and Private DNS policy states offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/e1188a0b48f0003ceef2dcfe11c4b0bed934510d/source-previews/archived-network-policy/TryHardToxin-archived-network-policy-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/e1188a0b48f0003ceef2dcfe11c4b0bed934510d/source-previews/archived-network-policy/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/archived-network-policy/v0.1.0/receipt.json) |
| [Archived Installer Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/d5e85755e50864a8832a76a9a131ebdd2b69b6df/source-previews/archived-installer-review/v0.1.0/README.md) | Review archived installer provenance without disclosing app names | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/d5e85755e50864a8832a76a9a131ebdd2b69b6df/source-previews/archived-installer-review/TryHardToxin-archived-installer-review-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/d5e85755e50864a8832a76a9a131ebdd2b69b6df/source-previews/archived-installer-review/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/archived-installer-review/v0.1.0/receipt.json) |
| [Archived WebView Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/185630fee77189e6f1060abc899604740532dcbf/source-previews/archived-webview-review/v0.1.0/README.md) | Review saved WebView provider and corroborated version offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/185630fee77189e6f1060abc899604740532dcbf/source-previews/archived-webview-review/TryHardToxin-archived-webview-review-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/185630fee77189e6f1060abc899604740532dcbf/source-previews/archived-webview-review/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/archived-webview-review/v0.1.0/receipt.json) |
| [Archived Control Comparison v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/2171c380955ba8e5f491b2244bfc0088f95804e2/source-previews/archived-control-comparison/v0.1.0/README.md) | Compare saved hardening controls and export only counts | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/2171c380955ba8e5f491b2244bfc0088f95804e2/source-previews/archived-control-comparison/TryHardToxin-archived-control-comparison-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/2171c380955ba8e5f491b2244bfc0088f95804e2/source-previews/archived-control-comparison/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/archived-control-comparison/v0.1.0/receipt.json) |
| [Saved Patch Policy v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/c4aa645ecafcb157fc873a25e18fa51f4fb050e1/source-previews/saved-patch-policy/v0.1.0/README.md) | Run the same saved patch policy with exact byte identity | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/c4aa645ecafcb157fc873a25e18fa51f4fb050e1/source-previews/saved-patch-policy/TryHardToxin-saved-patch-policy-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/c4aa645ecafcb157fc873a25e18fa51f4fb050e1/source-previews/saved-patch-policy/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/saved-patch-policy/v0.1.0/receipt.json) |
| [Patch Floor Transitions v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/a1b1f4b4fda6585a4920aee1199a807b62d087e9/source-previews/patch-floor-transitions/v0.1.0/README.md) | Compare patch policy states between authenticated before and after snapshots | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/a1b1f4b4fda6585a4920aee1199a807b62d087e9/source-previews/patch-floor-transitions/TryHardToxin-patch-floor-transitions-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/a1b1f4b4fda6585a4920aee1199a807b62d087e9/source-previews/patch-floor-transitions/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/patch-floor-transitions/v0.1.0/receipt.json) |
| [Archived Patch Layer Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/04f97b2b8e78a1c9459116723651a3f0f1fc0b27/source-previews/archived-patch-layer-review/v0.1.0/README.md) | Review system vendor and boot patch dates from a trusted saved audit ZIP | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/04f97b2b8e78a1c9459116723651a3f0f1fc0b27/source-previews/archived-patch-layer-review/TryHardToxin-archived-patch-layer-review-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/04f97b2b8e78a1c9459116723651a3f0f1fc0b27/source-previews/archived-patch-layer-review/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/archived-patch-layer-review/v0.1.0/receipt.json) |
| [Renamed Source Download v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/a3fbe73876f92448e519d89a6116b2c9c267cb39/source-previews/renamed-source-download/v0.1.0/README.md) | Verify the same ZIP after a browser renames it | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/a3fbe73876f92448e519d89a6116b2c9c267cb39/source-previews/renamed-source-download/TryHardToxin-renamed-source-download-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/a3fbe73876f92448e519d89a6116b2c9c267cb39/source-previews/renamed-source-download/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/renamed-source-download/v0.1.0/receipt.json) |
| [Download Registry Capacity v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/45f8ca4657280f1d30d6e886ca1a91ad42fdee98/source-previews/download-registry-capacity/v0.1.0/README.md) | Support larger bounded source download histories | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/45f8ca4657280f1d30d6e886ca1a91ad42fdee98/source-previews/download-registry-capacity/TryHardToxin-download-registry-capacity-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/45f8ca4657280f1d30d6e886ca1a91ad42fdee98/source-previews/download-registry-capacity/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/download-registry-capacity/v0.1.0/receipt.json) |
| [Trusted Checkout Verification v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/d7e0db740666e3aa8c61112667b17c3bbe29cb41/source-previews/trusted-checkout-verification/v0.1.0/README.md) | Verify a download using one trusted checkout manifest digest | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/d7e0db740666e3aa8c61112667b17c3bbe29cb41/source-previews/trusted-checkout-verification/TryHardToxin-trusted-checkout-verification-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/d7e0db740666e3aa8c61112667b17c3bbe29cb41/source-previews/trusted-checkout-verification/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/trusted-checkout-verification/v0.1.0/receipt.json) |
| [Source Download Index v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/90c161d7d0692cdfebdd1a99d223b9f1ec86b866/source-previews/source-download-index/v0.1.0/README.md) | Browse exact source ZIPs, checksums and receipts | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/90c161d7d0692cdfebdd1a99d223b9f1ec86b866/source-previews/source-download-index/TryHardToxin-source-download-index-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/90c161d7d0692cdfebdd1a99d223b9f1ec86b866/source-previews/source-download-index/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-download-index/v0.1.0/receipt.json) |
| [Verified Source Unpack v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/f4cbe0caea4b8a14ec90b22cdc11dc30dea5d1c8/source-previews/verified-source-unpack/v0.1.0/README.md) | Verify and unpack an exact public source ZIP | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/f4cbe0caea4b8a14ec90b22cdc11dc30dea5d1c8/source-previews/verified-source-unpack/TryHardToxin-verified-source-unpack-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/f4cbe0caea4b8a14ec90b22cdc11dc30dea5d1c8/source-previews/verified-source-unpack/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/verified-source-unpack/v0.1.0/receipt.json) |
| [Workflow Step Parity v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/73a16f31bf6e725b1f8b2e30587d557fb796447a/source-previews/workflow-step-parity/v0.1.0/README.md) | Compare saved workflow step inventories offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/73a16f31bf6e725b1f8b2e30587d557fb796447a/source-previews/workflow-step-parity/TryHardToxin-workflow-step-parity-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/73a16f31bf6e725b1f8b2e30587d557fb796447a/source-previews/workflow-step-parity/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/workflow-step-parity/v0.1.0/receipt.json) |
| [Android Manifest Resource Links v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/96cdc583d5ae2c09f2489de8aeb44a350c6cfcfe/source-previews/android-manifest-resource-links/v0.1.0/README.md) | Resolve literal manifest resource references offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/96cdc583d5ae2c09f2489de8aeb44a350c6cfcfe/source-previews/android-manifest-resource-links/TryHardToxin-android-manifest-resource-links-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/96cdc583d5ae2c09f2489de8aeb44a350c6cfcfe/source-previews/android-manifest-resource-links/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-manifest-resource-links/v0.1.0/receipt.json) |
| [Source ZIP Layout v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/618201e66261b78a50842fc393a352f7fb9a2d88/source-previews/source-zip-layout/v0.1.0/README.md) | Check source ZIP metadata and declared membership | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/618201e66261b78a50842fc393a352f7fb9a2d88/source-previews/source-zip-layout/TryHardToxin-source-zip-layout-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/618201e66261b78a50842fc393a352f7fb9a2d88/source-previews/source-zip-layout/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-zip-layout/v0.1.0/receipt.json) |
| [Host Test Parity v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/5acdbf4af1be85f5d1bcf3aa8d4d7cd0246feed2/source-previews/host-test-parity/v0.1.0/README.md) | Compare exact test coverage across saved host runs | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/5acdbf4af1be85f5d1bcf3aa8d4d7cd0246feed2/source-previews/host-test-parity/TryHardToxin-host-test-parity-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/5acdbf4af1be85f5d1bcf3aa8d4d7cd0246feed2/source-previews/host-test-parity/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-test-parity/v0.1.0/receipt.json) |
| [Preview Download Link Check v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/e2f8acb3a880d2d27f4c8d7f54ce8125bd1ca20f/source-previews/preview-download-link-check/v0.1.0/README.md) | Check public README links against pinned release receipts | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/e2f8acb3a880d2d27f4c8d7f54ce8125bd1ca20f/source-previews/preview-download-link-check/TryHardToxin-preview-download-link-check-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/e2f8acb3a880d2d27f4c8d7f54ce8125bd1ca20f/source-previews/preview-download-link-check/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/preview-download-link-check/v0.1.0/receipt.json) |
| [Portable Source Preview v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/03115bd403aee0c2c240c1e8a54f109ede2e59b1/source-previews/portable-source-preview/v0.1.0/README.md) | Package exact source ZIPs with optional uncompressed members | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/03115bd403aee0c2c240c1e8a54f109ede2e59b1/source-previews/portable-source-preview/TryHardToxin-portable-source-preview-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/03115bd403aee0c2c240c1e8a54f109ede2e59b1/source-previews/portable-source-preview/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/portable-source-preview/v0.1.0/receipt.json) |
| [JVM Policy Evidence Verify v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/883453efb7a0d4c5f648493ac0cbd63ac151ed75/source-previews/jvm-policy-evidence-verify/v0.1.0/README.md) | Verify saved Java policy-test logs and assertion count offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/883453efb7a0d4c5f648493ac0cbd63ac151ed75/source-previews/jvm-policy-evidence-verify/TryHardToxin-jvm-policy-evidence-verify-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/883453efb7a0d4c5f648493ac0cbd63ac151ed75/source-previews/jvm-policy-evidence-verify/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/jvm-policy-evidence-verify/v0.1.0/receipt.json) |
| [Source Preview Registry Verify v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/7ea53251fb29ed65c97bb7bb2ffca82180dc85ea/source-previews/source-preview-registry-verify/v0.1.0/README.md) | Audit anchored preview receipts and downloadable source packages | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/7ea53251fb29ed65c97bb7bb2ffca82180dc85ea/source-previews/source-preview-registry-verify/TryHardToxin-source-preview-registry-verify-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/7ea53251fb29ed65c97bb7bb2ffca82180dc85ea/source-previews/source-preview-registry-verify/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-preview-registry-verify/v0.1.0/receipt.json) |
| [Host Checkpoint Evidence Verify v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/26267a4f3a1b8ac8fe67d1d631a82c9135cd55c9/source-previews/host-checkpoint-evidence-verify/v0.1.0/README.md) | Check stored host evidence for exact checkpoint and log consistency | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/26267a4f3a1b8ac8fe67d1d631a82c9135cd55c9/source-previews/host-checkpoint-evidence-verify/TryHardToxin-host-checkpoint-evidence-verify-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/26267a4f3a1b8ac8fe67d1d631a82c9135cd55c9/source-previews/host-checkpoint-evidence-verify/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-checkpoint-evidence-verify/v0.1.0/receipt.json) |
| [Host Qualification Checkpoints v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/c378c6bee85cc2ecf752f6b54002914ad8c9a103/source-previews/host-qualification-checkpoints/v0.1.0/README.md) | Retain startup, active-stage and interrupted-stage qualification evidence | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/c378c6bee85cc2ecf752f6b54002914ad8c9a103/source-previews/host-qualification-checkpoints/TryHardToxin-host-qualification-checkpoints-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/c378c6bee85cc2ecf752f6b54002914ad8c9a103/source-previews/host-qualification-checkpoints/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-qualification-checkpoints/v0.1.0/receipt.json) |
| [Requirements Documentation Parity v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/9dfa35abc77f5a537158a8f77ed2d4fced6697d1/source-previews/requirements-documentation-parity/v0.1.0/README.md) | Check exact requirements Markdown/JSON parity and source paths | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/9dfa35abc77f5a537158a8f77ed2d4fced6697d1/source-previews/requirements-documentation-parity/TryHardToxin-requirements-documentation-parity-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/9dfa35abc77f5a537158a8f77ed2d4fced6697d1/source-previews/requirements-documentation-parity/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/requirements-documentation-parity/v0.1.0/receipt.json) |
| [Acceptance Evidence Binding v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/7bf2dd203d80137e7422a5230bd3b609af3b2be7/source-previews/acceptance-evidence-binding/v0.1.0/README.md) | Bind exact-build case evidence to verified local files | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/7bf2dd203d80137e7422a5230bd3b609af3b2be7/source-previews/acceptance-evidence-binding/TryHardToxin-acceptance-evidence-binding-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/7bf2dd203d80137e7422a5230bd3b609af3b2be7/source-previews/acceptance-evidence-binding/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/acceptance-evidence-binding/v0.1.0/receipt.json) |
| [Android Audit Findings Replay v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/90b13ec411218d76b50d07ad3455467e77523fe9/source-previews/android-audit-findings-replay/v0.1.0/README.md) | Recompute audited findings and confirm unchanged before/after snapshots | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/90b13ec411218d76b50d07ad3455467e77523fe9/source-previews/android-audit-findings-replay/TryHardToxin-android-audit-findings-replay-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/90b13ec411218d76b50d07ad3455467e77523fe9/source-previews/android-audit-findings-replay/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-audit-findings-replay/v0.1.0/receipt.json) |
| [Source Integrity Hardening v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/190ec0b233695a3469e889769d8d80acf6981eef/source-previews/source-integrity-hardening/v0.1.0/README.md) | Verify bounded regular-file hashes and reject ambiguous source declarations | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/190ec0b233695a3469e889769d8d80acf6981eef/source-previews/source-integrity-hardening/TryHardToxin-source-integrity-hardening-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/190ec0b233695a3469e889769d8d80acf6981eef/source-previews/source-integrity-hardening/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-integrity-hardening/v0.1.0/receipt.json) |
| [Qualification Evidence Retention Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/ef5c70d5dcf2344908ab157720f67575cd5d1897/source-previews/qualification-evidence-retention/v0.1.0/README.md) | Check exact-run evidence retention dates against a selected review deadline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/ef5c70d5dcf2344908ab157720f67575cd5d1897/source-previews/qualification-evidence-retention/TryHardToxin-qualification-evidence-retention-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/ef5c70d5dcf2344908ab157720f67575cd5d1897/source-previews/qualification-evidence-retention/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/qualification-evidence-retention/v0.1.0/receipt.json) |
| [Android Instrumentation Coverage Verify v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/6268340179bbd6e642d1a69cb5cc861271cd8896/source-previews/android-instrumentation-coverage/v0.1.0/README.md) | Check actual executed instrumentation coverage across three recorded Android versions | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/6268340179bbd6e642d1a69cb5cc861271cd8896/source-previews/android-instrumentation-coverage/TryHardToxin-android-instrumentation-coverage-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/6268340179bbd6e642d1a69cb5cc861271cd8896/source-previews/android-instrumentation-coverage/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-instrumentation-coverage/v0.1.0/receipt.json) |
| [Emulator APK Evidence Match v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/c7a11e84baee1b92f2139f8404edc02ede3ec57f/source-previews/emulator-apk-evidence-match/v0.1.0/README.md) | Match actual compiled debug APK bytes to three exact emulator reports | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/c7a11e84baee1b92f2139f8404edc02ede3ec57f/source-previews/emulator-apk-evidence-match/TryHardToxin-emulator-apk-evidence-match-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/c7a11e84baee1b92f2139f8404edc02ede3ec57f/source-previews/emulator-apk-evidence-match/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/emulator-apk-evidence-match/v0.1.0/receipt.json) |
| [Android Device Admin Declaration Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/c79da2b2ff1911d5e8719f7e8a09cbcd14a3f812/source-previews/android-admin-declaration-review/v0.1.0/README.md) | Check the declared Device Admin resource and policy grants offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/c79da2b2ff1911d5e8719f7e8a09cbcd14a3f812/source-previews/android-admin-declaration-review/TryHardToxin-android-admin-declaration-review-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/c79da2b2ff1911d5e8719f7e8a09cbcd14a3f812/source-previews/android-admin-declaration-review/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-admin-declaration-review/v0.1.0/receipt.json) |
| [Android Manifest Contract Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/4eb2ce4ff1e537073ab79366e18b1d52d16c7fd4/source-previews/android-manifest-contract/v0.1.0/README.md) | Check source manifest permission, export and application flag drift offline | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/4eb2ce4ff1e537073ab79366e18b1d52d16c7fd4/source-previews/android-manifest-contract/TryHardToxin-android-manifest-contract-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/4eb2ce4ff1e537073ab79366e18b1d52d16c7fd4/source-previews/android-manifest-contract/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-manifest-contract/v0.1.0/receipt.json) |
| [Android Build Contract Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/f44ab16758eb786e979431b856b5cad996d7e286/source-previews/android-build-contract/v0.1.0/README.md) | Check exact local Android build declarations without running Gradle | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/f44ab16758eb786e979431b856b5cad996d7e286/source-previews/android-build-contract/TryHardToxin-android-build-contract-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/f44ab16758eb786e979431b856b5cad996d7e286/source-previews/android-build-contract/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-build-contract/v0.1.0/receipt.json) |
| [Source Preview Receipt Verify v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/27a59345804e375e0d411d1f98d1f5510c86645f/source-previews/source-preview-receipt-verify/v0.1.0/README.md) | Verify trusted receipt bytes, checksums and the original source archive | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/27a59345804e375e0d411d1f98d1f5510c86645f/source-previews/source-preview-receipt-verify/TryHardToxin-source-preview-receipt-verify-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/27a59345804e375e0d411d1f98d1f5510c86645f/source-previews/source-preview-receipt-verify/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-preview-receipt-verify/v0.1.0/receipt.json) |
| [Private-Safe Audit Batch v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/050c4443dc44261b766b2370a27378d7a1202c59/source-previews/private-safe-audit-batch/v0.1.0/README.md) | Aggregate one or more archived audits without printing private raw records | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/050c4443dc44261b766b2370a27378d7a1202c59/source-previews/private-safe-audit-batch/TryHardToxin-private-safe-audit-batch-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/050c4443dc44261b766b2370a27378d7a1202c59/source-previews/private-safe-audit-batch/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/private-safe-audit-batch/v0.1.0/receipt.json) |
| [Source Preview Change Audit v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/e7254a126a14d8a1d3b0b6e40fb209484e650eb9/source-previews/source-preview-change-audit/v0.1.0/README.md) | Verify two preview ZIPs and check their exact reviewed file changes | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/e7254a126a14d8a1d3b0b6e40fb209484e650eb9/source-previews/source-preview-change-audit/TryHardToxin-source-preview-change-audit-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/e7254a126a14d8a1d3b0b6e40fb209484e650eb9/source-previews/source-preview-change-audit/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/source-preview-change-audit/v0.1.0/receipt.json) |
| [Qualification Delivery Audit v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/96c83188ce621f1cf04e782377c1d3842346606c/source-previews/qualification-delivery-audit/v0.1.0/README.md) | Reconcile nine required jobs, ten artifact records and the verified summary ZIP | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/96c83188ce621f1cf04e782377c1d3842346606c/source-previews/qualification-delivery-audit/TryHardToxin-qualification-delivery-audit-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/96c83188ce621f1cf04e782377c1d3842346606c/source-previews/qualification-delivery-audit/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/qualification-delivery-audit/v0.1.0/receipt.json) |
| [Host Qualification Evidence Verify v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/0a2ed34a55938399c6093f8f5c836caf63ae55d0/source-previews/host-qualification-evidence/v0.1.0/README.md) | Verify saved Windows, macOS and Ubuntu host test evidence without exposing logs | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/0a2ed34a55938399c6093f8f5c836caf63ae55d0/source-previews/host-qualification-evidence/TryHardToxin-host-qualification-evidence-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/0a2ed34a55938399c6093f8f5c836caf63ae55d0/source-previews/host-qualification-evidence/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/host-qualification-evidence/v0.1.0/receipt.json) |
| [Android Qualification Trend v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/73ff01140385aecb072dd2953a14a9f953a5761a/source-previews/android-qualification-trend/v0.1.0/README.md) | Compare two runs for regressions, restored checks and environment drift | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/73ff01140385aecb072dd2953a14a9f953a5761a/source-previews/android-qualification-trend/TryHardToxin-qualification-trend-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/73ff01140385aecb072dd2953a14a9f953a5761a/source-previews/android-qualification-trend/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-qualification-trend/v0.1.0/receipt.json) |
| [Android Qualification Run Binding v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/58c1c30e3a005f56aaf68636dddb1b6984a1525b/source-previews/android-qualification-run-binding/v0.1.0/README.md) | Verify saved emulator reports belong to the intended GitHub run and commit before combining them. | [ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/58c1c30e3a005f56aaf68636dddb1b6984a1525b/source-previews/android-qualification-run-binding/TryHardToxin-qualification-run-binding-v0.1.0-source-preview.zip) · [Evidence](https://github.com/mitty93-lang/TryHardToxin/blob/58c1c30e3a005f56aaf68636dddb1b6984a1525b/source-previews/android-qualification-run-binding/v0.1.0/EVIDENCE.md) · [Receipt](source-previews/android-qualification-run-binding/v0.1.0/receipt.json) |
| [Android Qualification Matrix Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/c834f82452daa581ee936ea30b7213743ede5ad4/source-previews/android-qualification-matrix/v0.1.0/README.md) | Cross-check emulator test archives, exact Android versions and identical debug build digests. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/c834f82452daa581ee936ea30b7213743ede5ad4/source-previews/android-qualification-matrix/TryHardToxin-qualification-matrix-v0.1.0-source-preview.zip) |
| [Android Audit Delta v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/7ef08908f83c8d5769c686e4b28dc66e163af785/source-previews/android-audit-delta/v0.1.0/README.md) | Compare reported before and after states without revealing raw settings or device identifiers. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/7ef08908f83c8d5769c686e4b28dc66e163af785/source-previews/android-audit-delta/TryHardToxin-audit-delta-v0.1.0-source-preview.zip) |
| [Source Preview Packager v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/45a3d699f70674db37017fada305e7f6175ae073/source-previews/source-preview-packager/v0.1.0/README.md) | Rebuild a release ZIP from its verified source manifest without packaging unlisted files. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/45a3d699f70674db37017fada305e7f6175ae073/source-previews/source-preview-packager/TryHardToxin-source-preview-packager-v0.1.0-source-preview.zip) |
| [Android Audit Privacy Digest v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/1b9af5f16e4e34b8ac9e1eb2ba9b0e32cd5e2b9a/source-previews/android-audit-privacy-digest/v0.1.0/README.md) | Share audit finding counts without sending device identifiers or raw logs. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/1b9af5f16e4e34b8ac9e1eb2ba9b0e32cd5e2b9a/source-previews/android-audit-privacy-digest/TryHardToxin-audit-privacy-digest-v0.1.0-source-preview.zip) |
| [Android Evidence Bundle Verification v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/804faed2ea744b6285ce6f04c4932e34242982f5/source-previews/android-evidence-bundle/v0.1.0/README.md) | Verify Android evidence ZIP bytes against a trusted fingerprint and check the complete audit-file receipt. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/804faed2ea744b6285ce6f04c4932e34242982f5/source-previews/android-evidence-bundle/TryHardToxin-evidence-bundle-verifier-v0.1.0-source-preview.zip) |
| [Android Partition Patch Policy Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/066c923710091a9acb6ad0a2402ba82d57bea261/source-previews/android-patch-layer-review/v0.1.0/README.md) | Check reported Android patch dates against independent system, vendor, and boot policy floors. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/066c923710091a9acb6ad0a2402ba82d57bea261/source-previews/android-patch-layer-review/TryHardToxin-patch-layer-review-v0.1.0-source-preview.zip) |
| [Android WebView Provider Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/dcb2e27451497b6243d77af7a3cbe1c68eecefb0/source-previews/android-webview-review/v0.1.0/README.md) | Verify reported active WebView provider, integer version floor, and preparation state from an authorized Android audit. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/dcb2e27451497b6243d77af7a3cbe1c68eecefb0/source-previews/android-webview-review/TryHardToxin-webview-provider-review-v0.1.0-source-preview.zip) |
| [Android Network Policy Review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/ae548628364d2f8dbdde1f3af5db55f1a7e926ca/source-previews/android-network-policy/v0.1.0/README.md) | Compare authorized Android audit exports with explicit global proxy and Private DNS expectations. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/ae548628364d2f8dbdde1f3af5db55f1a7e926ca/source-previews/android-network-policy/TryHardToxin-network-policy-review-v0.1.0-source-preview.zip) |
| [Android installer review v0.1.0](https://github.com/mitty93-lang/TryHardToxin/blob/02b2ab31babd4a25e913a7c1358c1264037e166c/source-previews/android-installer-review/v0.1.0/README.md) | Review the installer of record for third-party apps in authorized Android audits, with private aggregate counts by default. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/02b2ab31babd4a25e913a7c1358c1264037e166c/source-previews/android-installer-review/TryHardToxin-installer-review-v0.1.0-source-preview.zip) |
| [Android hardening review](https://github.com/mitty93-lang/TryHardToxin/blob/4e68b3d7e7480c020781b7aab8298a0c40fe1ada/source-previews/android-hardening-review/README.md) | Check authorized Android audit exports against the four hardening settings and distinguish mismatch from missing evidence. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/4e68b3d7e7480c020781b7aab8298a0c40fe1ada/source-previews/android-hardening-review/TryHardToxin-hardening-review-source-preview.zip) |
| [Offline APK provenance](https://github.com/mitty93-lang/TryHardToxin/blob/7ed252911b10c456393379575933611a8b5c10e4/source-previews/apk-provenance/README.md) | Check a local APK against an independently trusted SHA-256 digest and exact signing-certificate set without installing it. | [Source ZIP](https://raw.githubusercontent.com/mitty93-lang/TryHardToxin/7ed252911b10c456393379575933611a8b5c10e4/source-previews/apk-provenance/TryHardToxin-apk-provenance-source-preview.zip) |

</details>

### Production engineering commitment

Deliver genuine, working end-to-end software. Replace incomplete functionality, verify the exact compiled artifact on applicable platforms, preserve evidence and distribute signed installable releases only after qualification. Regression fixtures supplement real-world testing; they do not replace it.

The intended assurance level is rigorous protection against sophisticated threats, not an assertion of military certification, universal malware removal or guaranteed immunity. A compromised boot chain may require independently verified OEM recovery; unsupported devices may need migration to supported hardware.

## Frequently asked questions

**Is it free?** Yes. The project is MIT licensed and has no paid application tier.

**Does it require root?** No. The companion requires authorized USB debugging; the native app uses documented Android permissions and existing management authority.

**Does it work on Samsung Galaxy phones?** Samsung is a priority target. The companion supports general Android inspection and official Samsung update guidance. Exact model and One UI qualification is tracked separately.

**Will it erase my phone?** The default companion transaction is non-destructive and journaled. The companion preserves the current bootloader state and checks update compatibility. Always back up before firmware maintenance.

**Can it prove I have no spyware or rootkit?** No single reported setting or local audit establishes absence of compromise. The project distinguishes observations, verified controls and independently qualified outcomes.

**Where can I get an APK?** Test artifacts are associated with GitHub Actions runs when available. Use the official releases channel for future qualified production downloads; do not install unverified copies from third-party mirrors.

## Contributing

Security engineers, Android developers, QA testers, documentation contributors and users are welcome. Useful contributions include verified device compatibility findings, defensive control improvements, reproducible test cases, accessibility feedback and documentation fixes.

Start with [GitHub Issues](https://github.com/mitty93-lang/TryHardToxin/issues) or a focused pull request. Include device model, Android version, expected versus observed behavior and sanitized evidence. For security vulnerabilities, use private vulnerability reporting if available; do not publish sensitive logs or credentials.

Run the local qualification suite before submitting changes:

```sh
python tools/qualification.py
```

## Cumulative project roadmap

The [complete requirements ledger](docs/REQUIREMENTS.md) preserves all connected development tracks: both application editions, compatible updates across every software layer, advanced defensive mitigation and remediation, an expanding threat catalog, real Android and OEM qualification, continuous R&D, signed installable releases, distributed public availability, and professional public documentation. These are development objectives with separately recorded evidence, not a declaration that every feature is complete. New work adds to the existing roadmap.

## Project resources

| Resource | Purpose |
| --- | --- |
| [Engineering protocol](docs/ENGINEERING.md) | Continuous R&D and binding production standard |
| [Security model](docs/SECURITY.md) | Authorization, privacy, defensive scope and recovery |
| [Acceptance protocol](docs/ACCEPTANCE.md) | Build-specific defensive evidence |
| [Qualification ledger](docs/QUALIFICATION.md) | Test history and engineering results |
| [Release process](docs/RELEASE.md) | Signing, verification and distribution |
| [Project presentation](site/index.html) | Branded presentation source |
| [Source integrity manifest](SOURCE-SHA256.json) | SHA-256 digests of tracked source files |

## License and credits

Created by **Adam Joseph Rivers**, founder of **Synthicsoft Labs LLC**. Released under the [MIT License](LICENSE). Android, Google Play, Samsung and other product names belong to their respective owners; TryHardToxin is an independent project.

<div align="center">
  <img src="site/mark.svg" width="44" alt="">
  <p><strong>TryHardToxin — Make security accessible. Make persistence difficult.</strong></p>
  <p><a href="https://github.com/mitty93-lang/TryHardToxin">Source code</a> · <a href="https://github.com/mitty93-lang/TryHardToxin/issues">Community</a> · <a href="https://github.com/mitty93-lang/TryHardToxin/actions">Engineering evidence</a></p>
</div>
