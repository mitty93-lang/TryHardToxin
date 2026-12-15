# Continuous engineering protocol

Research → develop → test → analyze → optimize → retest → validate → publish → repeat.

Every catalog case has an observable defensive outcome, a test scope, and a build-specific evidence record. Unresolved cases are prioritized for another R&D iteration rather than counted as successful. Keep the actual evidence and the next corrective action. Use concise reports and retain diagnostic logs separately.

## Current scope and next milestone

- **PC companion:** the read-only audit ran on official Android debug emulators and produced evidence for patch, installed-app, network and configuration review. Host tests ran on Linux, Windows and macOS. The companion implements an authorized, reversible four-setting maintenance transaction; those read-only emulator runs do not qualify physical USB writes or rollback.
- **Native Android:** the debug SDK build installed and ran on API 35, 36 and 37.2. [Audit Share Expiry’s qualification](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49579234291) covered ten native tests per API, including local audit display, report disclosure and deletion, screen/focus privacy, and limited-share review. Device-owner policy enforcement, Samsung One UI hardware, OEM OTA installation and production signing are separate acceptance gates.
- **Next milestone: integrated update assurance (THT-R02/R04/R05/R07/R09/R10).** Reconcile the companion’s read-only device inventory with pinned official OEM advisories for the exact build. Report OS, vendor, boot, WebView and Google Play layer results separately, with source and evidence hashes. Exercise exact public entry points on retained authentic emulator audits and reject omitted, altered or wrong-build evidence. This is a planned milestone, not shipped functionality.

## Continuity by design

- Independent host-platform, JVM, APK compilation, and exact-version emulator tracks run independently where dependencies permit. Matrix failures do not cancel sibling jobs. Aggregate results and preserve artifacts even after a partial run.
- Retry repeatable SDK and build infrastructure operations using bounded exponential backoff. Use alternate officially listed system-image variants for the same Android API, and separate CI jobs for other Android versions. Never count a different API or an unexecuted test as the requested scope.
- The local qualification runner executes all independent stages, records each result immediately, hashes diagnostic logs, and returns a nonzero status if any required stage is incomplete. This status is a release input, not a reason to abandon unrelated engineering work.
- Run independent checks after an assertion failure when the test environment remains usable. Preserve the original failure even if a subsequent infrastructure retry succeeds; retain CI logs for diagnosis.
- Device-side operations remain transactional: authorization, exact device identity, boot integrity, OEM signatures, battery state, and rollback journals are mandatory where applicable. Never blindly retry firmware writes, modify a substituted device, weaken security controls, or auto-erase data to clear an error. Route unsupported or interrupted device operations to appropriate recovery and continue independent offline analysis.
- Publish source-preview updates and evidence as engineering progresses. Production distribution requires verified signed artifacts and actual applicable device qualification. Release checks do not alter safety or evidence requirements to obtain a green status.

## Run the local tracks

```sh
python tools/qualification.py
```

The workflow uses a dedicated debug APK artifact for emulation and records Android API 35, 36 and 37.2 separately. A compiled test APK is not a production-signed release. No private device reports are uploaded by this pipeline.

## Scheduled development and catalog growth

- The independent hourly defensive catalog workflow refreshes recent official Android advisory metadata, CISA KEV overlap and Android-scoped MITRE records, and preserves normalized results as CI artifacts. Partial-source status is retained; new snapshots never erase historical engineering evidence.
- The acceptance track exports the current specification and runs the regression suite independently of live feeds. Public metadata remains inert and cannot authorize device operations or executable code.
- Full qualification runs on changes and once daily, independently of the hourly feed refresh. Each run records exact build and platform scope.
- Recurring R&D reviews the catalog, prioritizes applicability and control gaps, uses statistical classification for defensive triage, implements and tests improvements, and records provenance, verified outcomes and remaining work. Expand from authoritative advisories, published defensive research and benign representative scenarios, not generated exploits.
- Distribute only qualified signed builds via the existing release process. Development cadence is independent of production release approval. Preserve the latest qualified build until its replacement is verified.

## Binding production engineering standard

Production deliverables must implement genuine end-to-end behavior on the qualified target. Placeholders, mocked enforcement, cosmetic success indicators, demo-only paths, and fabricated evidence are not deliverables. Identify and replace any such paths with real supported functionality. Unit fixtures remain supplementary regression aids only; they cannot satisfy platform, hardware, mitigation, or production-release evidence.

For every claimed capability, record actual execution on the applicable Android framework and, where necessary, authorized OEM hardware, including the exact build, OS/device scope, expected behavior, observed behavior, and evidence hash. Verify install, launch, protection, recovery, compatibility and regression behavior for the exact compiled artifact. Production artifacts must be signed, installable, independently verified, and traceable to the source revision. Preserve the most recent qualified release while the next candidate is improved.

Treat all incomplete evidence and implementation gaps as prioritized corrective engineering work; continue independent tracks and retest. Never label a source preview, debug build, unit test or synthetic simulation as a production release or verified real-world mitigation. Security assurance claims must match demonstrated scope; formal military certification requires applicable independent assessment.

## Cumulative requirements and handoff

Read [all cumulative requirements](REQUIREMENTS.md) and the machine-readable [ledger](../requirements.json) before choosing the next R&D work item. Select a tractable change without dropping any independent track. Preserve stable IDs, existing functional coverage, tests and prior evidence. Track new guidance as an addition unless explicitly superseded. Update status only with real evidence. Run the requirements traceability check as part of qualification; its success does not certify a feature or release. Each handoff records affected IDs, actual changes, verification, and remaining requirements.

## Preventative operational maintenance

Run the independent [CI maintenance track](CI-MAINTENANCE.md) alongside product development. Inspect actual workflow jobs, artifacts, toolchain changes and recurring dependencies, diagnose root causes, implement targeted repairs and verify by rerunning affected checks. Preserve failure evidence and do not substitute another API or suppress assertions. Continue independent development tracks during infrastructure repairs.
