# TryHardToxin: Android Network Policy Review v0.1.0

Review whether recorded Android global HTTP proxy and Private DNS settings match an explicit owner policy. The offline command distinguishes missing or conflicting settings from matches and prints no endpoints or device identifiers. The audit also records the AOSP global PAC setting through the existing authorized read-only collector.

## Use it

Extract the [source ZIP](../TryHardToxin-network-policy-review-v0.1.0-source-preview.zip). Use Python 3.10+ and one completed authorized audit folder:

```sh
python tools/review_network_policy.py /path/to/audit \
  --expect-proxy none --expect-private-dns opportunistic
```

The values shown are examples; select the direct proxy and Private DNS modes expected in your environment. See [full instructions](../../../docs/NETWORK-POLICY-REVIEW.md) for strict DNS hostnames, IPv6 proxy input and exit codes.

## Verification

The checker reprocessed three independently verified Android emulator audit exports. It marked global proxy and Private DNS unverified on all three because the archived audits did not establish PAC state or an explicit DNS mode. This release adds PAC collection but never invents values for archived reports. See [evidence and references](EVIDENCE.md) for artifact hashes and scope.

**Creator:** Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. Existing [MIT terms](../../../LICENSE) apply. This source preview includes no production APK, user-device writes, network probes or hardware qualification.
