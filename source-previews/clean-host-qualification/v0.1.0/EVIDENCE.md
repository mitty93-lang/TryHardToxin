# Clean Host Qualification replay

Compared two fresh extractions of public Qualification Job Triage, source ZIP SHA-256 `e6db0d29a60b35d6eaa9d795c22a067a8cb5d228ab7d3548c83acf437a581b24`. Both completed all five actual host qualification stages. The original runner left three undeclared cache directories; the corrected runner left none, keeping the directory strict-clean with all 336 source hashes verified. The work was done in isolated copies with external evidence folders. Two regression tests exercise real compilation with an external cache and disposal of the CLI's temporary cache.
