# Source Preview Change Audit

**In plain language.** Before handing out a new source preview, check that it changes only the files you reviewed. Give the tool both downloaded previews, their trusted SHA-256 checksums and a JSON list of exactly which paths should be added, removed or modified. The report names unexpected and expected-but-missing changes without extracting or running the software.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Independently obtain the two ZIP digests from their immutable release receipts. Write the approved path list from the code and release review, not from the candidate ZIP. Use keys `schema` (integer 1), `added`, `removed` and `modified` (arrays of paths). Approve exact file names as archived, with slash separators and case preserved. This comparison concerns each declared file's bytes, not ZIP compression, ordering or timestamps.

```sh
python tools/audit_source_preview_changes.py \
  --base previous.zip 2f4cd1f38b14c8871841e6eb34657e1e01f8a5d22f1e418cb13b293c00d7569d \
  --candidate current.zip 1db1ef1c97173bccb008aae84cccb53489b0584400b0d536c097dddf20e372f7 \
  --approved source-previews/source-preview-change-audit/v0.1.0/approved-example.json
```

In this replay, the baseline is the [Host Qualification Evidence Verify preview](https://github.com/mitty93-lang/TryHardToxin/blob/0a2ed34a55938399c6093f8f5c836caf63ae55d0/source-previews/host-qualification-evidence/v0.1.0/README.md) and the candidate is the [Qualification Delivery Audit preview](https://github.com/mitty93-lang/TryHardToxin/blob/96c83188ce621f1cf04e782377c1d3842346606c/source-previews/qualification-delivery-audit/v0.1.0/README.md). Each payload byte hash is verified before comparison. The tool also checks member closure, bounded ZIP decoding and cross-platform path aliases. Exit 0 means observed changes matched the list exactly, 1 means review is required, and 2 means an archive or approval could not be verified. Passing this capability does not certify or install an APK.

Use approval schema 2 with `base_sha256` and `candidate_sha256` to bind the reviewed paths to an exact ordered ZIP pair. Schema 1 remains valid for path-only review and is marked unbound. See [Source Approval Binding](../source-previews/source-approval-binding/v0.1.0/README.md).
