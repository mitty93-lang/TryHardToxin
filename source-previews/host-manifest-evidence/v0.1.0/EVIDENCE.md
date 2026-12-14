# Host Manifest Evidence qualification

Ran the actual anchored five-stage host workflow on the source-only preview, zipped the six evidence records, and independently replayed the verifier with the exact ZIP digest and trusted source manifest. It matched all five logs and the original source digest. An unrelated manifest digest was rejected. Regression tests cover active and final checkpoint persistence, matching and wrong anchors, unchanged behavior for earlier unanchored records, and rejection of malformed evidence fields.
