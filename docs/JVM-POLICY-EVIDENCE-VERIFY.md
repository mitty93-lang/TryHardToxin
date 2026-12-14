# Verifying saved JVM qualification evidence

Use [JVM Policy Evidence Verify](../source-previews/jvm-policy-evidence-verify/v0.1.0/README.md) to check an official saved `jvm-evidence` archive. Pin the digest independently to the exact run's artifact metadata and get the required assertion count from the test revision under review. The verifier reports hashes of the two expected logs and checks the reported assertion count. It neither accesses Android nor relies on the host having a Java installation. See the [real replay](../source-previews/jvm-policy-evidence-verify/v0.1.0/EVIDENCE.md).
