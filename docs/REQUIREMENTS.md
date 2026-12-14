# Cumulative project requirements

Canonical additive specification for TryHardToxin. This records the full connected scope of the project, not merely the latest request. Every track remains active until independently qualified or explicitly superseded with retained history. A track marked partial or open is an engineering requirement, not a feature claim.

## THT-R01 — Mission and accessibility

**Requirement:** Free, open-source, professionally engineered Android defense. No application subscription, account, API key, hidden telemetry or paid protection tier. Preserve the TryHardToxin name and Synthicsoft Labs attribution.

**Acceptance:** Verify license, dependencies, installation and accessible local-first use.

**Current planning status:** partial.

**Traceability:** [README.md](../README.md) · [LICENSE](../LICENSE) · [docs/SECURITY.md](../docs/SECURITY.md)

## THT-R02 — USB companion

**Requirement:** Install, connect an authorized Android device and launch on Windows and Python-capable Linux/macOS hosts; support PowerShell or Python entry points. Automate supported maintenance end to end.

**Acceptance:** Real USB tests on each claimed host; identity, authorization, supported updates, recovery and verification.

**Current planning status:** partial.

**Traceability:** [tryhardtoxin.py](../tryhardtoxin.py) · [autonomous.py](../autonomous.py) · [Run-TryHardToxin.ps1](../Run-TryHardToxin.ps1)

## THT-R03 — Standalone Android

**Requirement:** Native installable app without a PC during normal operation. Target an install-and-launch user experience, including periodic authorized maintenance; honor platform permissions and management authority.

**Acceptance:** Build, sign, install, launch and verify supported controls in personal and managed modes.

**Current planning status:** partial.

**Traceability:** [android/app/build.gradle](../android/app/build.gradle) · [android/app/src/main/java/com/synthicsoft/tryhardtoxin/MainActivity.java](../android/app/src/main/java/com/synthicsoft/tryhardtoxin/MainActivity.java) · [android/app/src/main/java/com/synthicsoft/tryhardtoxin/Guardian.java](../android/app/src/main/java/com/synthicsoft/tryhardtoxin/Guardian.java)

## THT-R04 — Full update lifecycle

**Requirement:** Pursue newest compatible authentic OS, OEM firmware, bootloader, modem, vendor/chipset, Mainline, WebView, system and user app updates. Automate supported OEM/installer pathways; verify signatures, exact compatibility and installed state.

**Acceptance:** Demonstrate eligible updates, mismatch rejection, data preservation, interruption recovery, post-update verification and legitimate functionality.

**Current planning status:** partial.

**Traceability:** [tryhardtoxin.py](../tryhardtoxin.py) · [autonomous.py](../autonomous.py) · [docs/SECURITY.md](../docs/SECURITY.md)

## THT-R05 — Advanced threat defense

**Requirement:** Address sophisticated persistent threats, APT and state-sponsored threat families, surveillance and spyware, malware, rootkits, bootkits, privileged abuse, network interception and known exploited vulnerabilities through prevention, patching, detection, hardening, mitigation, remediation and recovery.

**Acceptance:** Demonstrate effective controls and legitimate functionality for each applicable case, including independent hardware/OEM evidence where necessary.

**Current planning status:** partial.

**Traceability:** [threat_catalog.py](../threat_catalog.py) · [acceptance.py](../acceptance.py) · [autonomous.py](../autonomous.py) · [android/app/src/main/java/com/synthicsoft/tryhardtoxin/PolicyEngine.java](../android/app/src/main/java/com/synthicsoft/tryhardtoxin/PolicyEngine.java)

## THT-R06 — Prior reported TTPs

**Requirement:** Preserve prior reported defensive concerns about persistent components, update interference, overlays, privileged access, proxy/DNS manipulation and remote access. Treat them as hypotheses and preserve source provenance.

**Acceptance:** Trace each reported concern to relevant catalog cases and qualified defensive outcomes; do not infer attribution or compromise from an indicator alone.

**Current planning status:** partial.

**Traceability:** [threat_catalog.py](../threat_catalog.py) · [drift.py](../drift.py) · [docs/SECURITY.md](../docs/SECURITY.md)

## THT-R07 — Expanding threat catalog

**Requirement:** Ingest and normalize public Android/OEM/chipset advisories, CISA KEV, CVEs, MITRE Mobile ATT&CK, public malware/tool metadata and defensive research, including variants and emerging threats. Expand coverage across the Android attack surface using defensive categories, deduplication and applicability evidence.

**Acceptance:** Maintain stable family IDs, traceable source records, exact affected scopes, mitigation requirements and coverage-gap history. Keep metadata inert; no exploit generation or payload execution.

**Current planning status:** partial.

**Traceability:** [threat_catalog.py](../threat_catalog.py) · [intel_index.py](../intel_index.py) · [.github/workflows/continuous-catalog.yml](../.github/workflows/continuous-catalog.yml)

## THT-R08 — Statistical expansion

**Requirement:** Use Naive Bayes and related methods for defensive triage, grouping, gap discovery and prioritization; classification never authorizes an action or constitutes a verified fix.

**Acceptance:** Evaluate classification quality on labeled public metadata and track unknown/ambiguous cases; verify real controls independently.

**Current planning status:** partial.

**Traceability:** [acceptance.py](../acceptance.py) · [tests/test_acceptance.py](../tests/test_acceptance.py)

## THT-R09 — Catalog-driven acceptance

**Requirement:** Use every applicable catalog case to guide implementation, benign representative defensive tests, mitigation verification and rework. Aim for very broad coverage, including the stated 95–99% ambition; do not convert catalog completion into a probability of attacker failure or guarantee.

**Acceptance:** For each case, exact build and target scope, demonstrate observable defensive outcomes, authentic evidence, compatibility and recovery. Track missing and conflicting evidence without awarding credit.

**Current planning status:** partial.

**Traceability:** [Acceptance Evidence Binding](ACCEPTANCE-EVIDENCE-BINDING.md) · [acceptance.py](../acceptance.py) · [docs/ACCEPTANCE.md](../docs/ACCEPTANCE.md) · [docs/QUALIFICATION.md](../docs/QUALIFICATION.md) · [tools/bind_acceptance_evidence.py](../tools/bind_acceptance_evidence.py)

## THT-R10 — Real virtual qualification

**Requirement:** Acquire official Android emulator images and test actual framework behavior, with Android 17 / One UI 9 and Galaxy A-series as priority targets where available. Keep AOSP/Google emulator results distinct from Samsung hardware/One UI. Exercise real install, launch, policy behavior and maintenance in disposable authorized environments.

**Acceptance:** Retain actual logs, image/API identifiers, artifact hashes, observed outcomes and regression results; qualify applicable Samsung devices separately.

**Current planning status:** open.

**Traceability:** [Android Audit Findings Replay](ANDROID-AUDIT-FINDINGS-REPLAY.md) · [Android Instrumentation Coverage Verify](ANDROID-INSTRUMENTATION-COVERAGE.md) · [Emulator APK Evidence Match](EMULATOR-APK-EVIDENCE-MATCH.md) · [Private-Safe Audit Batch](PRIVATE-SAFE-AUDIT-BATCH.md) · [Qualification Trend](ANDROID-QUALIFICATION-TREND.md) · [Qualification Run Binding](ANDROID-QUALIFICATION-RUN-BINDING.md) · [tools/avd.py](../tools/avd.py) · [tools/ci_avd.py](../tools/ci_avd.py) · [.github/workflows/qualification.yml](../.github/workflows/qualification.yml) · [tools/review_qualification_run_binding.py](../tools/review_qualification_run_binding.py) · [tools/review_qualification_trend.py](../tools/review_qualification_trend.py) · [tools/audit_privacy_batch.py](../tools/audit_privacy_batch.py) · [tools/verify_emulator_apk_evidence.py](../tools/verify_emulator_apk_evidence.py) · [tools/verify_android_instrumentation_coverage.py](../tools/verify_android_instrumentation_coverage.py) · [tools/replay_android_audit_findings.py](../tools/replay_android_audit_findings.py)

## THT-R11 — Continuous R&D and recovery

**Requirement:** Research, develop, test, analyze, optimize, retest, validate, publish and repeat. Continue independent tracks after failures; use bounded infrastructure retries and alternative supported pathways; retain evidence and turn deficiencies into corrective work. Preserve device-write safety and release gates.

**Acceptance:** CI runs independently; demonstrate retained outcomes, retries, recovery and non-regression. Recurring R&D must read all cumulative requirements and carry forward every open track.

**Current planning status:** partial.

**Traceability:** [Source Preview Receipt Verify](SOURCE-PREVIEW-RECEIPT-VERIFY.md) · [Source Preview Change Audit](SOURCE-PREVIEW-CHANGE-AUDIT.md) · [Qualification Delivery Audit](QUALIFICATION-DELIVERY-AUDIT.md) · [Host Qualification Evidence](HOST-QUALIFICATION-EVIDENCE.md) · [docs/ENGINEERING.md](../docs/ENGINEERING.md) · [tools/qualification.py](../tools/qualification.py) · [tools/retry.py](../tools/retry.py) · [.github/workflows/qualification.yml](../.github/workflows/qualification.yml) · [.github/workflows/continuous-catalog.yml](../.github/workflows/continuous-catalog.yml) · [tools/verify_host_qualification.py](../tools/verify_host_qualification.py) · [tools/audit_qualification_delivery.py](../tools/audit_qualification_delivery.py) · [tools/audit_source_preview_changes.py](../tools/audit_source_preview_changes.py) · [tools/verify_source_preview_receipt.py](../tools/verify_source_preview_receipt.py)

## THT-R12 — Production assurance

**Requirement:** Deliver actual working end-to-end software with rigorous security assurance. No placebo, mock enforcement, placeholders, fabricated evidence or demo-only paths as deliverables. Unit fixtures are supplementary only. Replace incomplete functional paths and perform robust polish, performance, usability and compatibility testing.

**Acceptance:** Verify exact compiled artifact, actual installation and launch, effective controls, recovery and regression on relevant targets. Independent review and applicable formal certification required before claiming military certification.

**Current planning status:** open.

**Traceability:** [docs/ENGINEERING.md](../docs/ENGINEERING.md) · [docs/ACCEPTANCE.md](../docs/ACCEPTANCE.md) · [docs/RELEASE.md](../docs/RELEASE.md)

## THT-R13 — Compiled releases

**Requirement:** Deliver ready-to-install compiled mobile APKs and convenient PC packages, not just source. Maintain production signing identity, versioning, authentic updates, integrity manifests, documented install/upgrade and recovery routes; preserve previous qualified release.

**Acceptance:** Build and sign release artifact; verify publisher certificate, SHA-256 and actual installed release on applicable targets; independently retrieve published bytes.

**Current planning status:** open.

**Traceability:** [android/app/build.gradle](../android/app/build.gradle) · [tools/verify_release.py](../tools/verify_release.py) · [docs/RELEASE.md](../docs/RELEASE.md)

## THT-R14 — Distributed availability

**Requirement:** Aim for approximately 150 distinct free, durable, public download hosts where permitted, prioritizing no user signup, account, setup or API key. Prefer no publisher signup where supported. Build an interconnected, discoverable canonical mirror directory linking back to the original project and verified artifacts. No spam or unapproved uploads; distinguish durable availability goals from proven permanence.

**Acceptance:** Verify provider terms, authorized upload, anonymous retrieval, independent artifact hash/signature, stable links and periodic health. Count only verified mirrors and keep links discoverable without misrepresenting hosting.

**Current planning status:** open.

**Traceability:** [Source Preview Registry Verify](SOURCE-PREVIEW-REGISTRY-VERIFY.md) · [tools/verify_source_preview_registry.py](../tools/verify_source_preview_registry.py) · [site/mirrors.json](../site/mirrors.json) · [site/index.html](../site/index.html) · [docs/RELEASE.md](../docs/RELEASE.md)

## THT-R15 — Public presentation and support

**Requirement:** Maintain polished, professional, informative README and presentation with mission, origin, inspiration, audience, scope, features, architecture, use cases, edition comparisons, prerequisites, installation, status, privacy, FAQ, attribution and contribution paths. Incorporate community feedback and accessibility improvements.

**Acceptance:** Verify links, commands and capability statements against source and evidence; inspect presentation and README on supported devices; update public docs with releases without deleting prior requirements.

**Current planning status:** partial.

**Traceability:** [README.md](../README.md) · [site/index.html](../site/index.html) · [site/mark.svg](../site/mark.svg) · [tools/check_preview_download_links.py](../tools/check_preview_download_links.py) · [tools/render_source_downloads.py](../tools/render_source_downloads.py) · [Source preview downloads](SOURCE-PREVIEW-DOWNLOADS.md)

## THT-R16 — Additive continuity and scope preservation

**Requirement:** Every user instruction is cumulative unless explicitly superseded. New guidance extends a connected work track, not the entire project replacement. Preserve prior implementation, open gaps, requirements, regression tests, evidence, public documentation and distribution plans. Record deliberate changes and reasons; avoid redundant or destructive rewrites.

**Acceptance:** Stable requirement IDs and independent status, regression and evidence trails; validate traceability on every qualification run. Review the entire ledger before each R&D iteration.

**Current planning status:** partial.

**Traceability:** [docs/ENGINEERING.md](../docs/ENGINEERING.md) · [tools/qualification.py](../tools/qualification.py) · [docs/REQUIREMENTS.md](../docs/REQUIREMENTS.md) · [requirements.json](../requirements.json)

## THT-R17 — Preventative CI and operational maintenance

**Requirement:** Continuously inspect workflows, failed jobs, artifact integrity, SDK and dependency compatibility and scheduled task continuity. Diagnose and repair root causes in parallel with all existing R&D tracks; never mask failures or weaken qualification.

**Acceptance:** Record incident evidence, implement targeted repairs, execute affected real workflows, retain prior results and keep independent tracks operating.

**Current planning status:** partial.

**Traceability:** [Host Checkpoint Evidence Verify](HOST-CHECKPOINT-EVIDENCE-VERIFY.md) · [tools/verify_host_qualification.py](../tools/verify_host_qualification.py) · [Host Qualification Checkpoints](HOST-QUALIFICATION-CHECKPOINTS.md) · [tools/qualification.py](../tools/qualification.py) · [Source Integrity Hardening](SOURCE-INTEGRITY-HARDENING.md) · [Qualification Evidence Retention Review](QUALIFICATION-EVIDENCE-RETENTION.md) · [Android Device Admin Declaration Review](ANDROID-ADMIN-DECLARATION-REVIEW.md) · [Android Manifest Contract Review](ANDROID-MANIFEST-CONTRACT.md) · [Android Build Contract Review](ANDROID-BUILD-CONTRACT.md) · [docs/CI-MAINTENANCE.md](../docs/CI-MAINTENANCE.md) · [tools/ci_avd.py](../tools/ci_avd.py) · [tests/test_pipeline.py](../tests/test_pipeline.py) · [.github/workflows/qualification.yml](../.github/workflows/qualification.yml) · [.github/workflows/continuous-catalog.yml](../.github/workflows/continuous-catalog.yml) · [tools/review_android_build_contract.py](../tools/review_android_build_contract.py) · [tools/review_android_manifest_contract.py](../tools/review_android_manifest_contract.py) · [tools/review_android_admin_declarations.py](../tools/review_android_admin_declarations.py) · [tools/review_qualification_retention.py](../tools/review_qualification_retention.py) · [tools/check_requirements_parity.py](../tools/check_requirements_parity.py) · [docs/REQUIREMENTS-DOCUMENTATION-PARITY.md](../docs/REQUIREMENTS-DOCUMENTATION-PARITY.md) · [JVM Policy Evidence Verify](JVM-POLICY-EVIDENCE-VERIFY.md) · [tools/verify_jvm_policy_evidence.py](../tools/verify_jvm_policy_evidence.py) · [tools/build_source_preview.py](../tools/build_source_preview.py) · [tools/check_host_test_parity.py](../tools/check_host_test_parity.py) · [tools/check_source_zip_layout.py](../tools/check_source_zip_layout.py) · [tools/check_manifest_resource_links.py](../tools/check_manifest_resource_links.py) · [tools/check_workflow_step_parity.py](../tools/check_workflow_step_parity.py)

## Continuity

Review [the machine-readable ledger](../requirements.json), existing source, qualification results and prior handoff before every R&D cycle. New requirements are additive unless expressly superseded. Preserve historical results and the latest qualified release. An individual incomplete track does not cancel independent work. Do not confuse the project target with demonstrated functionality.
