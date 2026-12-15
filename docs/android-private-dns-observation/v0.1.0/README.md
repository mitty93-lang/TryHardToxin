# Android Private DNS Observation v0.1.0

The native dashboard now explains the reported Off, Automatic and provider modes instead of displaying an internal settings string. It treats missing and unfamiliar values as unavailable and makes no claim that the active network actually uses encrypted DNS. See the [Android settings guide](https://support.google.com/pixelphone/answer/2819583).

The archive contains the pure Java formatter, dashboard integration diff, and its six boundary tests. Compile the packaged formatter and test with JDK 17 using `javac -d build`, then run `java -cp build com.synthicsoft.tryhardtoxin.PrivateDnsObservationTest`. No settings were modified and no network requests or device tests were performed. MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
