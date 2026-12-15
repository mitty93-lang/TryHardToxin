# Android Audit Age v0.1.0

The native dashboard distinguishes when it last refreshed the display from the age of the saved Guardian report. It labels an unavailable or future saved timestamp as unknown instead of implying that the report is current. The age is computed from the existing report timestamp and the device clock. Refresh does not start a special background job or change scheduling. Sharing behavior is unchanged.

This source preview includes the pure Java age formatter, eight cases, and the integration diff. Compile the two Java files with JDK 17 and run com.synthicsoft.tryhardtoxin.AuditAgeTest. The hosted JVM suite includes it. No live hardware or installable APK was tested.

MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
