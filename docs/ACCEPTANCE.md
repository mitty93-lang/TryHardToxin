# Defensive acceptance protocol

For each supported build, device/SKU/carrier and OS scope, obtain the catalog specification using `python acceptance.py`. Treat every unresolved case as engineering backlog. Evaluate known applicable CVEs against authoritative OEM patch evidence, not merely dates or CVE counts.

1. Synthetic: test defensive invariants, denial, recovery and legitimate functionality using benign fixtures; no live exploitation.
2. Emulator: exercise real Android framework behavior on a disposable image; record image, build, test procedure and result. Emulator outcomes are not proof of physical firmware security.
3. Hardware: independently verify required OEM-specific patch and integrity evidence on authorized devices. For forensic cases use established independent forensic workflows.
4. Record one entry per case/stage/build as JSON objects with `id`, `stage`, `build` (artifact SHA-256), `artifact_sha256` (evidence digest), `environment` (precise test scope), and `result` (`pass`, `fail` or `blocked`). Verify each artifact's digest and provenance independently before review. A syntactically complete ledger does not authenticate evidence.
5. Run the ledger checker. Missing, conflicting, invalid, or wrong-build records block case completeness. Independently review evidence, residual risks, regression results and signed release provenance before production approval.

Public threat metadata and Naive Bayes suggestions may prioritize additional cases. The classifier cannot create executable actions, predict all attacks, prove applicability or mark mitigation complete. Catalog coverage is not an attacker-success probability. Undisclosed vulnerabilities cannot be exhaustively enumerated.

Independent case and environment work continues when other cases need rework. Retain the original evidence and rerun the affected scope after the corrective change. Never substitute a passing synthetic or different Android API result for a required emulator or hardware result. See [engineering continuity](ENGINEERING.md).

Production evidence rule: fixtures and simulated adapters supplement regression testing only. Actual platform execution and applicable physical-device evidence are mandatory for real-world protection claims. Validate the exact shipped artifact, including installation, launch, effective control behavior, recovery, and evidence provenance. Replace placeholder controls rather than treating an example output or synthetic pass as proof. See [binding production engineering standard](ENGINEERING.md#binding-production-engineering-standard).

Track acceptance against both the defensive case catalog and [cumulative product requirements](REQUIREMENTS.md). Every applicable case and every product track retains its own scope, acceptance criteria and unresolved evidence. Catalog and product traceability are complementary, not interchangeable.

Use the [offline hardening review](HARDENING-REVIEW.md) after an authorized audit or maintenance run. An ordinary matching report qualifies only the recorded postconditions, not platform enforcement.
