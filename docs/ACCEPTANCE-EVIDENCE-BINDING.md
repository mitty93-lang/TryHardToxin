# Acceptance Evidence Binding

**In plain language.** Know which TryHardToxin catalogue checks have exact evidence files for the build under review. Point the tool at a local ledger and evidence directory. It verifies actual file hashes, distinguishes missing evidence from recorded failures, and does not print report contents.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

The tool reads the current acceptance catalogue and binds entries only to its known case and stage pairs. The ledger is a JSON object with `schema` (1), `build` (independently chosen SHA-256), and `entries`. Each entry has `id`, `stage`, `artifact` (portable slash-separated relative path), `sha256` (artifact bytes), and `result` (`pass`, `fail`, `blocked`, or `not_run`). Evidence paths must be confined ordinary files. Duplicate case/stage entries, conflicting digests and wrong-build ledgers are rejected. Analysts independently review whether an artifact actually tests its named stage on the selected build.

```sh
python tools/bind_acceptance_evidence.py \
  --ledger source-previews/acceptance-evidence-binding/v0.1.0/example-unfilled-ledger.json \
  --expected-build-sha256 69a2aee81692fda5620530691d26f6fe5dbd3911fd389f78ba640d261491b920 \
  --evidence-root .
```

The example deliberately has no case-specific evidence for the recorded debug artifact from [canonical CI run 49168163653](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49168163653). CI smoke tests should not populate case-specific records on their own. Exit 0 means all required stages have matching file bytes and recorded pass statuses; 1 means review; 2 means the inputs could not be validated. This does not authenticate who ran the tests, prove their scope, or qualify a production APK.
