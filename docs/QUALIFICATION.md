# Qualification ledger — 0.3.0 source preview

> The 0.3.0–0.5.1 entries below are historical. [Current native qualification](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49579234291) verifies debug SDK build/install, read-only companion audits and the native test suite on API 35, 36 and 37.2. It does not verify OEM hardware, physical writes or production signing. See [current scope](ENGINEERING.md#current-scope-and-next-milestone).

## Executed locally
- Host: 41/41 Python stateful tests; previous 28 + 13 autonomous regression tests.
- Mobile policy engine: 11/11 JVM synthetic tests using the actual shared Java logic and a fake Android adapter.
- Previous published revision 8373b731: host CI Windows, Linux, macOS passed; mobile CI failed because sdkmanager was not found on PATH (run 49070272332).
- Current CI explicitly provisions Android SDK tools before APK compilation and Android 17 QPR2 instrumentation. This change is not yet qualified by an actual emulator.

## Release criteria
- Actual Android SDK compile, emulator boot, Android framework policy verification, Samsung One UI hardware, production APK signing, and anonymous mirrors remain unverified. Neither synthetic tests nor a policy setting proves absence of an implant. No claim of universal APT neutralization.

## 0.4.0 — local qualification
- Previous run 49070901399: Windows, Linux and macOS host jobs passed; Android setup failed installing the obsolete SDK `tools` package. New workflow uses the preinstalled SDK command-line tools directly, then compiles and boots the target image.
- Local stateful Python tests: 63 passed. Shared Java policy engine: 13 synthetic tests passed. CLI catalogue smoke test and Python compilation passed.
- Actual Android framework execution and OEM hardware remain release gates. The new catalog does not establish a percentage of attacks prevented.

## 0.4.1 — public defensive intelligence index
- 72 Python tests passed (nine additional index tests, including malformed data, filtering revoked records, platform scope, deduplication and provenance). Java policy simulations: 13 passed. Public live feed retrieval has not been demonstrated in the local runtime; tests use synthetic fixtures.

## 0.5.0 — catalog acceptance and instrumentation repair
- 84 Python tests and 13 Java policy simulations passed locally.
- Published 0.4.0 CI (49071590294) passed the three host operating systems; SDK provisioning succeeded. Mobile compilation failed specifically at the legacy android.test instrumentation API. This revision uses AndroidX test dependencies and a two-case instrumented smoke suite.
- The catalog acceptance ledger describes 24 defensive outcomes. None are certified neutralized by the ledger or by synthetic checks. No actual Android emulator or OEM hardware qualification has completed locally.
- The workflow stages a debug APK artifact separately before emulator boot. Debug artifacts are not production releases.

## v0.5.1 continuity revision
Previous CI run 49071892230: Windows, Linux and macOS host jobs passed; Android debug and instrumentation APKs compiled and were archived. The requested API 37.2 image package was not available under the specified SDK package ID. The new workflow discovers official same-API image variants and runs API 35, 36 and 37.2 independently; the JVM and APK tracks are separate. Local results are recorded in the v0.5.1 logs.

- Local regression result: 90 Python tests and 13 JVM simulations. Independent stage continuation, timeout/missing-command isolation, retry limits, exact emulator-image discovery, and manifest mismatch checks were exercised.

## Cumulative product qualification

The [requirements ledger](REQUIREMENTS.md) adds independently tracked acceptance criteria for each original and subsequent project objective. The traceability check validates scope and referenced files; it does not prove implementation, hardware qualification or production readiness. Preserve all earlier results and link future build-specific evidence to affected requirement IDs.

## CI preventative maintenance

Run 49076082907 passed host, JVM and Android APK compilation; three emulator jobs remained incomplete. See [incident diagnosis and corrective actions](CI-MAINTENANCE.md). Corrective source changes are not proof of successful emulator execution until the replacement run completes.

Run 49076466641: all host, JVM, APK build, API 35 and API 36 emulator jobs passed. API 37.2 booted but failed runtime minor-version verification. The full SDK property correction is tracked in CI-MAINTENANCE.md; actual retest required.


## Android Qualification Run Binding v0.1.0 — source preview

The new offline CLI binds archived emulator qualification evidence to the intended canonical run and commit. Actual artifacts from run 49116946957 for APIs 35, 36 and 37.2 matched official metadata, byte sizes, SHA-256, exact Android results and common debug build digests. A mismatched run ID on the same archives was rejected. All nine historical CI jobs passed. Local host and clean extracted source checks ran 177 Python tests, including ten new cases. This records archived debug-emulator evidence only; it does not establish production APK signing or OEM hardware qualification. See [the preview receipt](../source-previews/android-qualification-run-binding/v0.1.0/receipt.json).

## Android Qualification Trend v0.1.0 — source preview

The offline CLI replayed original Actions archives from runs 49116946957 and 49123622104. For exact emulator APIs 35, 36 and 37.2, all 24 observed stage executions remained passing and 30 hardening observations retained their prior status. The emulator images and build fingerprints were unchanged; app and test APK digests changed. This is a recorded emulator comparison. See [replay evidence](../source-previews/android-qualification-trend/v0.1.0/EVIDENCE.md).

## Host Qualification Evidence Verify v0.1.0 — source preview

The verifier replayed the original Windows, macOS and Ubuntu host bundles from canonical Actions run 49126533657. All 15 log hashes matched and all recorded host stages passed. Its summary does not include diagnostic text. See [the replay scope](../source-previews/host-qualification-evidence/v0.1.0/EVIDENCE.md).

## Qualification Delivery Audit v0.1.0 — source preview

Offline reconciliation of canonical run 49131196624 verified the original aggregate archive and confirmed all nine job and ten required artifact records. All four recorded aggregate tracks matched. See [the replay scope](../source-previews/qualification-delivery-audit/v0.1.0/EVIDENCE.md).

## Source Preview Change Audit v0.1.0 — source preview

Verified the two prior source previews using their public original ZIP bytes and independent release checksums: 141 baseline files, 147 candidate files, six approved additions, four approved modifications and no removals. See [the replay scope](../source-previews/source-preview-change-audit/v0.1.0/EVIDENCE.md).

## Private-Safe Audit Batch v0.1.0 — source preview

The offline CLI summarized the three API 35, 36 and 37.2 audit ZIPs from canonical run 49123622104. Independent counting reproduced the pooled report, observation and finding counts. See [the replay scope](../source-previews/private-safe-audit-batch/v0.1.0/EVIDENCE.md).

## Source Preview Receipt Verify v0.1.0 — source preview

Verified the receipts, checksum rows, original archive bytes, three inner manifests and all 461 declared source files across three earlier public previews. See [the replay scope](../source-previews/source-preview-receipt-verify/v0.1.0/EVIDENCE.md).

## Android Build Contract Review v0.1.0 — source preview

The offline checker matched canonical root and app declarations for SDK API 35/26/35, Java 17 source and target, AGP 8.9.2 and three directly declared instrumentation pins. It checks declaration drift without changing build files or CI. See [the replay scope](../source-previews/android-build-contract/v0.1.0/EVIDENCE.md).

## Android Manifest Contract Review v0.1.0 — source preview

Verified the checked-in Android XML against the reviewed manifest policy: one requested permission, three components with explicit export declarations, two guarded binding permissions and two intent filters, and literal backup and cleartext settings. The source manifest, build and CI workflow were unchanged. See [the replay scope](../source-previews/android-manifest-contract/v0.1.0/EVIDENCE.md).

## Android Device Admin Declaration Review v0.1.0 — source preview

The exact checked-in manifest resolved a single administrator XML definition. The receiver binding and action matched the reviewed policy, and the default resource declared zero administrator policy grants. See [the replay scope](../source-previews/android-admin-declaration-review/v0.1.0/EVIDENCE.md).

## Emulator APK Evidence Match v0.1.0 — source preview

Verified all four original debug qualification archives from canonical run 49152608066. The actual app and instrumentation APK digests matched those recorded by all three exact emulator API reports. See [the replay scope](../source-previews/emulator-apk-evidence-match/v0.1.0/EVIDENCE.md).

## Android Instrumentation Coverage Verify v0.1.0 — source preview

Verified original simulator evidence archives from canonical run 49155079085 and independently counted two SmokeTest executions on each exact emulator API 35, 36 and 37.2. This is six observed executions across API scopes, not six distinct test methods. See [the replay scope](../source-previews/android-instrumentation-coverage/v0.1.0/EVIDENCE.md).

## Qualification Evidence Retention Review v0.1.0 — source preview

Verified retention metadata for all ten original expected artifact records from run 49158320380. Seven-day and exact-expiry deadline replays produced the intended classifications without making claims about live availability or retrieving archive bytes. See [the replay scope](../source-previews/qualification-evidence-retention/v0.1.0/EVIDENCE.md).

## Source Integrity Hardening v0.1.0 — source preview

The existing host source-integrity stage now validates a bounded, unambiguous manifest and checks portable regular source files for exact SHA-256. Local canonical and clean ZIP replays matched. See [the replay scope](../source-previews/source-integrity-hardening/v0.1.0/EVIDENCE.md).

## Android Audit Findings Replay v0.1.0 — source preview

Verified the original archives from canonical run 49165007318 and reproduced all 96 recorded audit-only findings across the three exact emulator scopes. Each snapshot pair was byte-identical. See [the replay scope](../source-previews/android-audit-findings-replay/v0.1.0/EVIDENCE.md).

## Acceptance Evidence Binding v0.1.0 — source preview

The offline binder reconciles exact-build local evidence against the real catalogue's 24 cases and 62 required stage slots. It verifies the supporting file bytes without treating unrelated CI outcomes as case evidence. See [the replay scope](../source-previews/acceptance-evidence-binding/v0.1.0/EVIDENCE.md).

## Requirements Documentation Parity v0.1.0 — source preview

Repaired 15 missing human-facing source links across four requirements tracks and added Markdown/JSON parity checking to the existing traceability stage. The verified release matched all 17 requirements records and their declared source links without changing planning or qualification statuses. See [the replay scope](../source-previews/requirements-documentation-parity/v0.1.0/EVIDENCE.md).

## Host Qualification Checkpoints v0.1.0 — source preview

In a controlled local subprocess run, one stage completed and the next received a real interrupt after emitting a diagnostic. The host runner returned exit 130, preserved exact hashes for both logs, and left later stages unstarted. The existing host and CI interfaces were retained. See [the replay scope](../source-previews/host-qualification-checkpoints/v0.1.0/EVIDENCE.md).

## Host Checkpoint Evidence Verify v0.1.0 — source preview

Verified exact checkpoint metadata and 15 log hashes on all three original host archives from CI run 49177643438. Legacy run 49126533657 also verified. See [replay evidence](../source-previews/host-checkpoint-evidence-verify/v0.1.0/EVIDENCE.md).

## Source Preview Registry Verify v0.1.0 — source preview

Verified the old anchored checkout and repaired one missing historical checksum sidecar from its immutable bytes. All 19 modern releases and 3,528 packaged source file hashes then verified. Eleven older archives remain outside modern receipt coverage. See [the replay](../source-previews/source-preview-registry-verify/v0.1.0/EVIDENCE.md).

## JVM Policy Evidence Verify v0.1.0 — source preview

Verified the 285-byte official saved JVM artifact from exact run 49183944732, compiler output empty and 13/13 recorded assertions. See [replay evidence](../source-previews/jvm-policy-evidence-verify/v0.1.0/EVIDENCE.md).

## Portable Source Preview v0.1.0 — source preview

The optional stored mode avoids DEFLATE compression differences. The new default builder reproduced the original 338,102-byte archive exactly from the downloaded package. See [evidence](../source-previews/portable-source-preview/v0.1.0/EVIDENCE.md).

## Preview Download Link Check v0.1.0 — source preview

Verified exact README and receipt agreement across 22 prior supported rows, after adding the missing existing evidence and receipt links to one historical row. See [the replay](../source-previews/preview-download-link-check/v0.1.0/EVIDENCE.md).

## Host Test Parity v0.1.0 — source preview

Three saved Ubuntu, Windows and macOS archives from run 49177643438 contained the same 354 passing test IDs. See [the replay](../source-previews/host-test-parity/v0.1.0/EVIDENCE.md).

## Source ZIP Layout v0.1.0 — source preview

Verified both portable packaging modes against pinned real archives. See [the replay](../source-previews/source-zip-layout/v0.1.0/EVIDENCE.md).

## Android Manifest Resource Links v0.1.0 — source preview

One local reference resolved and one framework reference was reported separately from the canonical source. See [the replay](../source-previews/android-manifest-resource-links/v0.1.0/EVIDENCE.md).

## Workflow Step Parity v0.1.0 — source preview

Two terminal-success canonical qualification runs matched all nine jobs and 82 step records. See [the replay](../source-previews/workflow-step-parity/v0.1.0/EVIDENCE.md).

## Verified Source Unpack v0.1.0 — source preview

The enhanced receipt command unpacked 280 verified files from the preceding public ZIP, then the normal source-integrity tool rechecked every file. See [the replay](../source-previews/verified-source-unpack/v0.1.0/EVIDENCE.md).

## Source Download Index v0.1.0 — source preview

Generated a linked download page from 28 prior receipts and updated the public release channel wording. See [the replay](../source-previews/source-download-index/v0.1.0/EVIDENCE.md).

## Trusted Checkout Verification v0.1.0 — source preview

Verified a real published ZIP by project and version against an anchored checkout. See [evidence](../source-previews/trusted-checkout-verification/v0.1.0/EVIDENCE.md).

## Download Registry Capacity v0.1.0 — source preview

The existing preview registry and download renderer now accept a larger bounded archive history. The concrete replay verified all 30 supported receipts and 6,495 source file hashes. See [the evidence](../source-previews/download-registry-capacity/v0.1.0/EVIDENCE.md).

## Renamed Source Download v0.1.0 — source preview

Verified a browser-style renamed copy of a concrete public ZIP without relaxing the original receipt, canonical checksum name or file-hash checks. See [evidence](../source-previews/renamed-source-download/v0.1.0/EVIDENCE.md).

## Archived Patch Layer Review v0.1.0 — source preview

Applied an explicit demonstration policy offline to three exact prior canonical archives. See [the results](../source-previews/archived-patch-layer-review/v0.1.0/EVIDENCE.md).

## Patch Floor Transitions v0.1.0 — source preview

Replayed nine unchanged before/after policy states across three prior canonical emulator archives. See [evidence](../source-previews/patch-floor-transitions/v0.1.0/EVIDENCE.md).

## Saved Patch Policy v0.1.0 — source preview

Reproduced the previous explicit-date review from an independently identified policy file. See [evidence](../source-previews/saved-patch-policy/v0.1.0/EVIDENCE.md).

## Archived Control Comparison v0.1.0 — source preview

Replayed three authenticated canonical emulator archives in shareable counts-only mode. See [evidence](../source-previews/archived-control-comparison/v0.1.0/EVIDENCE.md).

## Archived WebView Review v0.1.0 — source preview

Replayed nine reported provider, corroboration and preparation checks across three exact canonical emulator archives. See [evidence](../source-previews/archived-webview-review/v0.1.0/EVIDENCE.md).

## Archived Installer Review v0.1.0 — source preview

Replayed three exact canonical emulator inventories in counts-only mode. See [evidence](../source-previews/archived-installer-review/v0.1.0/EVIDENCE.md).

## Archived Network Policy v0.1.0 — source preview

Replayed six reported policy transitions across three authenticated canonical emulator archives. See [evidence](../source-previews/archived-network-policy/v0.1.0/EVIDENCE.md).

## Source Integrity Report v0.1.0 — source preview

Verified 321 files from the preceding independently retrieved source preview using a pinned manifest and portable JSON report. See [evidence](../source-previews/source-integrity-report/v0.1.0/EVIDENCE.md).

## Strict Source Directory v0.1.0 — source preview

Verified a clean 325-file archive and detected an inert extra file without a change to any declared hash. See [evidence](../source-previews/strict-source-directory/v0.1.0/EVIDENCE.md).

## Source Approval Binding v0.1.0 — source preview

Verified a schema-2 path list against two actual immutable source ZIPs and their exact ordered hashes. See [evidence](../source-previews/source-approval-binding/v0.1.0/EVIDENCE.md).

## Qualification Job Triage v0.1.0 — source preview

Replayed exact in-progress and terminal snapshots from an actual qualification retry. See [evidence](../source-previews/qualification-job-triage/v0.1.0/EVIDENCE.md).

## Clean Host Qualification v0.1.0 — source preview

Both runners passed all five host stages on paired source copies, but only the corrected runner left a clean strict source tree. See [evidence](../source-previews/clean-host-qualification/v0.1.0/EVIDENCE.md).

## Anchored Host Qualification v0.1.0 — source preview

Verified failed preflight, all five anchored host stages and a final strict source check. See [evidence](../source-previews/anchored-host-qualification/v0.1.0/EVIDENCE.md).

## Host Manifest Evidence v0.1.0 — source preview

Verified the known source digest across five actual saved host stage logs and rejected a different expected digest. See [evidence](../source-previews/host-manifest-evidence/v0.1.0/EVIDENCE.md).

## Host Evidence Packager v0.1.0 — source preview

Repacked and verified five actual anchored logs twice with identical archive bytes. See [evidence](../source-previews/host-evidence-packager/v0.1.0/EVIDENCE.md).

## Host Evidence Comparison v0.1.0

Compare two trusted saved host qualification archives without exposing log text. See the [command](../source-previews/host-evidence-compare/v0.1.0/README.md).

## Preview Catalogue Comparison v0.1.0

Compare verified modern archive bindings between saved offline checkouts before distributing a revised index. See the [usage guide](../source-previews/preview-catalogue-compare/v0.1.0/README.md).

## Preview Rebuild Check v0.1.0

Reproduce a saved source-preview ZIP without running its contents. See the [command](../source-previews/preview-rebuild-check/v0.1.0/README.md).

## Preview Checksum Export v0.1.0

Export verified modern ZIP checksums for a second offline directory or archive mirror. See the [command](../source-previews/preview-checksum-export/v0.1.0/README.md).

## Qualification Retry Review v0.1.0

Compare two attempt-specific GitHub job exports for one exact qualification run. See the [command](../source-previews/qualification-retry-review/v0.1.0/README.md).

## Qualification Runner Evidence v0.1.0

Review exact saved CI job metadata without copying logs or guessing why a job was cancelled. See the [command](../source-previews/qualification-runner-evidence/v0.1.0/README.md).

## Android Backup Policy v0.1.0

Explicit legacy, cloud and Android device-transfer exclusions strengthen the manifest backup opt-out. See the [policy and offline verification](../source-previews/android-backup-policy/v0.1.0/README.md).

## Android Network Trust v0.1.0

Review the explicit system-only Android trust config and preserved offline app manifest. See [check instructions](../source-previews/android-network-trust/v0.1.0/README.md).

## Android Policy Write Guard v0.1.0

PolicyEngine rechecks authorization and effective policy before applying journaled changes. See the [scope and tests](../source-previews/android-policy-write-guard/v0.1.0/README.md).
