# Continuous engineering protocol

Research → develop → test → analyze → optimize → retest → validate → publish → repeat.

Every catalog case has an observable defensive outcome, a test scope, and a build-specific evidence record. Unresolved cases are prioritized for another R&D iteration rather than counted as successful. Keep the actual evidence and the next corrective action. Use concise reports and retain diagnostic logs separately.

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
