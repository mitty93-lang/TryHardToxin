# Host Qualification Evidence Verify

**In plain language.** A green job badge does not tell you whether a saved host report was copied intact. Give this tool the original report ZIP and its SHA-256 from the official artifact listing. It checks the five recorded host-stage logs and returns a short status report without printing any log contents.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

The verifier reads ZIP members in memory without extracting or executing them. It checks the trusted outer digest, expected member names, original stage order, log hashes, exit codes and aggregate result. A valid early-stop report returns a review result with unrecorded stages; an inconsistent aggregate, unsafe or extra ZIP member, wrong stage order, or hash mismatch is unverifiable. Output contains stage names and states, with no log excerpts or paths.

Use the checksum independently obtained from the [GitHub Actions artifact listing](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts) for the previously selected repository, run, and platform. Use the exact ZIP bytes served by GitHub. The tool does not authenticate or fetch that listing or determine which run or OS a hash belongs to. Treat a hash sent with the same untrusted ZIP as untrusted.

```sh
python tools/verify_host_qualification.py host-evidence-ubuntu-latest.zip \
  --expect-sha256 4b5ff381ad566805368185fcf94330a5f5e5d01fda565745418200024023b067
```

This historical checksum is for the Ubuntu host evidence from [run 49126533657](https://github.com/mitty93-lang/TryHardToxin/actions/runs/49126533657). Exit 0 means all five recorded stages passed, exit 1 means evidence verified but requires review, and exit 2 means the evidence could not be verified. This is host-stage evidence, separate from emulator, device and production APK qualification.

To require a saved host run to bind the independently trusted source manifest, add `--expect-manifest-sha256`. See [Host Manifest Evidence](../source-previews/host-manifest-evidence/v0.1.0/README.md).

Use the [Host Evidence Packager](../source-previews/host-evidence-packager/v0.1.0/README.md) to prepare a deterministic source qualification evidence ZIP.
