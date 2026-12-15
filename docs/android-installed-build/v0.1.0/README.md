# Android Installed Build v0.1.0

The native dashboard now shows the installed TryHardToxin package version and version code separately from the Android platform version. The code comes from the app's own package metadata, not a server or source tag. It supports older Android versions without relying on the API 28 version-code method and does not add package permissions or include this new line in the limited share.

The source preview contains the Java formatter, its six fixtures, and the native integration diff. Compile the two Java files with JDK 17 and run com.synthicsoft.tryhardtoxin.InstalledBuildTest. The hosted JVM suite runs it too. The reported version is not proof of signature or production qualification.

MIT; Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
