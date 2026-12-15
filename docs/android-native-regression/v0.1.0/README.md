# Android Native Regression Suite v0.1.0

Seven previously separate Android helper test suites now run as an exact, fail-fast list in the hosted JVM job. The same command runs offline from the source ZIP with JDK 17 and Python 3:

```sh
python -B tools/run_native_regressions.py
```

It tests patch dates, screen-lock observations, debug and Private DNS reporting, limited audit sharing, update screen fallback and update triage. A compile error, failed suite or timeout fails the job. Existing JVM evidence ZIP format and Android gates remain intact. These are pure Java tests, not OEM or physical-device qualification.

MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
