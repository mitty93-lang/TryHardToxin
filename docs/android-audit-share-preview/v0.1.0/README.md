# Android Audit Share Preview v0.1.0

The Android dashboard now previews precisely what it will share, and sends only the Android API level and whether a screen lock is configured. Tap Cancel to share nothing. The full audit remains visible locally; the shared text no longer includes the make/model, raw settings, patch date, or Guardian journal.

The source-only archive includes the pure text formatter, Java tests, and the dashboard integration diff. Run with JDK 17 from the extracted ZIP:

```sh
mkdir -p build
javac -d build android/app/src/main/java/com/synthicsoft/tryhardtoxin/SafeAuditShare.java docs/android-audit-share-preview/v0.1.0/SafeAuditShareTest.java
java -cp build com.synthicsoft.tryhardtoxin.SafeAuditShareTest
```

The formatter tests cover exact text, unknown state and malformed API levels. No real share recipient, installable APK or hardware was tested.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
