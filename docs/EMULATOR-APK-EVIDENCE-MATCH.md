# Emulator APK Evidence Match

**In plain language.** Check that the debug app and instrumentation test APKs saved by a CI build are the same bytes the three emulator reports say they tested. Give the tool an independently trusted artifact listing, the original compiled ZIP, and the original three emulator evidence ZIPs. It checks hashes without installing or inspecting APK contents.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

## Engineering About

Obtain the complete [GitHub Actions artifact listing](https://docs.github.com/en/rest/actions/artifacts?apiVersion=2022-11-28#list-workflow-run-artifacts) for the independently chosen canonical workflow run. Preserve the original repository, run, commit, size and digest fields. The verifier binds the compiled pair and three evidence ZIPs to that same run and exact source commit, verifies each complete archive, independently hashes the two actual nested APK members, and compares them with the report values for API 35, 36 and 37.2. It also checks that those reports describe successful exact-scope emulator qualification.

```sh
python tools/verify_emulator_apk_evidence.py \
  --metadata artifacts.json --run-id 49152608066 --head-sha 9edb6c59bc4abc24f8de0c3fc8b1166e7923a40d \
  --compiled-zip emulator-apks.zip --bundle 35 emulator-evidence-35.zip \
  --bundle 36 emulator-evidence-36.zip --bundle 37.2 emulator-evidence-37.2.zip
```

Exit 0 means all recorded scopes and both APK digest comparisons passed. Exit 1 means the trusted archive set was read but some evidence needs review; exit 2 means the inputs could not be verified. No APK is executed, redistributed or tested on a device by this command. The verified CI inputs were debug artifacts, not production-signed distributables.
