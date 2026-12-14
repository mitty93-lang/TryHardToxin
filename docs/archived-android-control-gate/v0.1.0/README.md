# Archived Android Control Gate v0.1.0

Before accepting old emulator evidence, require specific reported controls across all three supported emulator API archives. The offline tool binds ZIP hashes and sizes to saved official Actions metadata for one exact run and commit, then reports each API's missing, mismatching, or unverified required controls. It never connects to an emulator or applies a setting.

Run `python -B tools/gate_archived_android_controls.py --metadata ARTIFACTS.json --run-id RUN --head-sha SHA --bundle 35 API35.zip --bundle 36 API36.zip --bundle 37.2 API372.zip --require selinux_enforcing`. Add required controls with repeated --require. To require a minimum patch, use --require framework_patch_floor and --patch-floor YYYY-MM-DD. Exit 0 means the archived controls match, 1 means a control did not match, and 2 means the evidence was rejected.

Actual replay of GitHub run 49165007318 passed reported SELinux enforcing for all three APIs. An intentionally out-of-range patch floor returned review for all three. This covers saved emulator reports only, not live or physical devices, current device state, or production APKs.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
