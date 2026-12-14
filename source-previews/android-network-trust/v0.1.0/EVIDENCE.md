# Verification

The shipped manifest declares no INTERNET permission, retains usesCleartextTraffic=false, and links a base policy that also disables cleartext and specifies only system trust anchors. The offline checker verified the shipped source, and regressions rejected a user trust store, debug override, and unapproved INTERNET declaration. The new manifest policy snapshot changes only the networkSecurityConfig pointer relative to the previous reviewed snapshot, which is preserved. Runtime traffic and OEM enforcement were not tested.
