# Review Android proxy and Private DNS policy

Compare one completed TryHardToxin audit against the direct global HTTP proxy and Private DNS settings you expect. The reviewer does not connect to a device or network. The audit collects the reported values through the existing authorized read-only path and does not change settings.

```sh
python tools/review_network_policy.py /path/to/audit \
  --expect-proxy none --expect-private-dns opportunistic

python tools/review_network_policy.py /path/to/audit \
  --expect-proxy proxy.example.org:8080 --expect-private-dns hostname \
  --expect-private-dns-host resolver.example.org
```

Replace the example names with your own intended policy. A direct proxy takes `HOST:PORT` or bracketed IPv6 with a port; `none` expects neither a reported direct proxy nor a PAC. Strict Private DNS requires an exact hostname. The report compares names without resolving them. It returns only control statuses and fixed reason codes, not endpoints, audit paths or device identifiers.

A disagreement between two nonempty direct proxy observations is **conflicting**. Missing or invalid telemetry is **unverified**. A reported PAC is **not_matching** under the direct-or-none proxy policy; the report does not fetch or execute a PAC. Older audits that did not capture the PAC setting are unverified even if they contain proxy host and port. An unset or missing Private DNS mode is also unverified; the tool does not guess the OS default.

Exit code **0** means both recorded comparison groups match. Exit **1** means review, including a mismatch or unavailable values. Exit **2** means the evidence or explicit policy could not be read. The local manifest is checked before assessing `after.json`; that does not authenticate the device. These observations do not verify resolver performance, active connections, VPNs, app-specific proxies, certificate trust or interception. See [AOSP setting definitions](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/core/java/android/provider/Settings.java) and [TryHardToxin security boundaries](SECURITY.md).

**Scope:** THT-R05, THT-R06 and THT-R09. Qualification CI runs the checker on real read-only Android emulator audits. A documented review outcome is accepted as evidence the tool correctly reported, not that the device met the example policy.

For a trusted single-audit ZIP, supply its independently trusted digest using `--archive-sha256`. Add `--compare-before` to display policy-state transitions from both verified snapshots. See [Archived Network Policy](../source-previews/archived-network-policy/v0.1.0/README.md).
