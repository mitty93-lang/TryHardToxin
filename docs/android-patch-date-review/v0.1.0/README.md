# Android Patch Date Review v0.1.0

The native dashboard stops treating a reported patch date later than the device's date as meeting the configured reference. It displays the exact reference date and reports invalid or absent dates as unknown. This is an offline comparison of Android's reported date and the device clock. It does not set the clock, verify patch provenance, check update eligibility, or change policy.

The archive contains the pure Java helper, its seven boundary tests and the integration delta. To run the tests with JDK 17 from the extracted archive:

```sh
mkdir -p build
javac -d build android/app/src/main/java/com/synthicsoft/tryhardtoxin/PatchDateReview.java docs/android-patch-date-review/v0.1.0/PatchDateReviewTest.java
java -cp build com.synthicsoft.tryhardtoxin.PatchDateReviewTest
```

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
