# Host Qualification Checkpoints

**In plain language.** If a TryHardToxin qualification run is stopped, the report now shows what already finished and which stage was interrupted. The runner saves an initial checkpoint, records the active stage before starting it, and preserves the interrupted stage's partial log when it receives an ordinary keyboard interrupt.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

The existing qualification command remains unchanged:

```sh
python tools/qualification.py --out qualification-results/local-review
```

Use a fresh output directory. The runner atomically replaces `qualification.json` before and after stages, records the planned order and active stage, and hashes completed diagnostics in bounded chunks. A handled keyboard interrupt produces exit 130, records the interrupted log and result, and does not start later stages. Ordinary command failure or timeout still lets independent stages proceed. A forced process kill can leave the most recent running checkpoint, with no completed result for the active stage; no restart, test pass, or production qualification is inferred.

Host qualification places Python cache files in a disposable directory. When checking a fresh extraction with strict integrity, pass `--out` to a new external evidence folder. See [Clean Host Qualification](../source-previews/clean-host-qualification/v0.1.0/README.md).

A fresh source extraction can be qualified with an independently trusted manifest digest. Pass `--manifest-sha256` and an external evidence folder. See [Anchored Host Qualification](../source-previews/anchored-host-qualification/v0.1.0/README.md).
