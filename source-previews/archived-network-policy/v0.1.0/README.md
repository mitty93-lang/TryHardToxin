# Archived Network Policy v0.1.0

**In plain language.** Compare Android's saved global proxy and Private DNS settings against your expectations. Use a completed audit folder or trusted ZIP. Add `--compare-before` to see whether either setting changed its policy status during the recorded audit.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python tools/review_network_policy.py emulator-evidence.zip --archive-sha256 TRUSTED_ZIP_SHA256 --expect-proxy none --expect-private-dns opportunistic --compare-before
```

The command reports status and transition labels, never raw DNS or proxy addresses. It does not probe the network, modify settings or determine whether observed traffic complied. See [the actual replay](EVIDENCE.md).
