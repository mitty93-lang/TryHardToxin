# BuildEvidence v0.1.0

Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC

Input [Android build fingerprint, observations]. Each observation is [fingerprint, stage, boolean outcome]. Summarize supplied records for that exact build. Missing, conflicting and failed observations remain separate.

Python 3.10+ standard library. PowerShell example from this folder

    '["A", [["A", "device", true], ["B", "device", false]]]' | python main.py
    python test.py

Expected JSON output

    {"synthetic": "missing", "emulator": "missing", "device": "pass"}

See cases.json for input/output pairs. A null expected result means invalid input and exit code 1. Offline engineering candidate for TryHardToxin.
