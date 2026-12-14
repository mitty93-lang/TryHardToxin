# Release and distribution

1. Run unit, negative-path, CLI integration and actual AVD tests; preserve logs. Run Galaxy A series / One UI device tests on Samsung Remote Test Lab or authorized physical hardware for claims about Samsung-specific behavior.
2. Build release APK using Android Studio/Gradle; use an offline-maintained publisher keystore, verify `apksigner verify --verbose --print-certs`, publish SHA-256 and signer fingerprint. Independently verify the artifact and exact signer set using the [offline APK verifier](APK-PROVENANCE.md). Never distribute CI debug keys as production identities.
3. Generate source archive and signed checksum manifest, publish via canonical GitHub release. Re-download each public artifact and verify exact bytes. Do not upload personal reports.
4. Mirror only to providers that permit software binaries, have stable public downloads and permit publisher uploads. Public anonymous downloads are distinct from anonymous uploads. No provider has been verified here to guarantee permanent hosting; no mirror is marked active without a successful upload and independent download/hash verification. A mirror directory should link canonical source, publisher signature, and verified mirrors, not silently substitute artifacts.
5. Repeat qualification for each release. Reject a release where a required test fails or has not been run. No production-readiness claim until actual device and release-signing gates pass.

Canonical destination: https://github.com/mitty93-lang/TryHardToxin

Engineering continuity: follow [the continuous engineering protocol](ENGINEERING.md). An incomplete release criterion creates a tracked engineering requirement; it does not cancel independent tests, source-preview publication, or evidence collection. Only repeatable build infrastructure is automatically retried. Production signing and release approval remain separate from debug build availability.

Binding production standard: publish actual compiled, signed, installable and independently verified software only after end-to-end qualification of the exact distributed artifact. Mock enforcement, placeholder features, cosmetic success indicators and simulated evidence are not production deliverables. Continue R&D until deficiencies are corrected; see [engineering standard](ENGINEERING.md#binding-production-engineering-standard). Scope security assurance claims to demonstrated outcomes.

## Cumulative distribution objective

Maintain both compiled PC and signed native Android delivery tracks. The target is approximately 150 independently verified, permitted public distribution locations, favoring free, durable, anonymous access and no publisher signup where available. Maintain a canonical directory and reciprocal links where hosts permit them. The registry records actual verified artifacts; an empty registry is not a distribution success. Never upload without provider authorization or represent temporary hosting as guaranteed permanence. See [requirements THT-R13 and THT-R14](REQUIREMENTS.md).

## Download and verify source

From the [source download index](SOURCE-PREVIEW-DOWNLOADS.md), download the ZIP, receipt and `SHA256SUMS` from the same row. Keep the original ZIP filename when possible. If your browser adds a suffix such as `(1)`, pass the actual path to `--archive` and add `--accept-local-filename`. Do not edit the checksum file. The commit identifier is in the ZIP link. Obtain the receipt SHA-256 from a separately trusted checkout or independently authenticated record, not from an untrusted mirror. The verifier itself belongs in the trusted checkout.

```text
python tools/verify_source_preview_receipt.py --receipt receipt.json --receipt-sha256 TRUSTED_RECEIPT_SHA256 --expected-commit PINNED_ARTIFACT_COMMIT --checksums SHA256SUMS --archive ORIGINAL_SOURCE_PREVIEW.zip --extract-to verified-source
```

With a trusted full checkout, use its independently trusted manifest SHA-256 and select the release by slug and version instead:

```text
python tools/verify_source_preview_receipt.py --trusted-checkout . --manifest-sha256 TRUSTED_MANIFEST_SHA256 --preview PREVIEW_SLUG VERSION --archive ORIGINAL_SOURCE_PREVIEW.zip --extract-to verified-source
```

On success, the archive lands in the new `verified-source` directory. To check it again after moving or copying files, run `python tools/source_integrity.py` from that directory. Leave out `--extract-to` if you need verification without writing. These source packages do not install Android software and contain no production APK.
