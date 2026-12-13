# Verification evidence

The new CLI independently read archive bytes for API 35, 36, and 37.2 from
[GitHub Actions run 49116946957](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49116946957),
head `e065ac40f78c07b692c3ef2cd1da18cd91fa9ac3`. Official artifact-list
records were read with the GitHub connector; its complete ten-entry first
page was represented in the documented response shape. The three artifacts
were retrieved separately: ID `16677278332` (35), `16677665791` (36), and
`16677581862` (37.2). All matched listed sizes and SHA-256 digests. Exact
API checks and common debug app/test build digests matched. An independent
run-ID mismatch replay was rejected. No logs or downloaded artifacts from
the historical run are included.

Ten new host tests cover metadata identity, duplicate entries/digests, missing
or incomplete listings, malformed documents, mismatched archive bytes and
retaining a fixture failure's matrix-review exit status. Unit
fixtures do not establish device behavior. The current package is a source
preview with no device-facing changes.
