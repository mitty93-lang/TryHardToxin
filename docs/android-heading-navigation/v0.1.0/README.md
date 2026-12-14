# Android Heading Navigation v0.1.0

The native Android dashboard identifies its app title and section labels as accessibility headings on API 28 and above. Screen readers that support heading navigation can use those labels to move between sections. The status text remains ordinary text, and API 26–27 keeps its original presentation.

This source delta changes only heading metadata. Run `python -B docs/android-heading-navigation/v0.1.0/check.py android/app/src/main/java/com/synthicsoft/tryhardtoxin/MainActivity.java` from the repository. The source test rejects loss of the API guard or section headings. Android's [View reference](https://developer.android.com/reference/android/view/View#setAccessibilityHeading(boolean)) documents the API. No device or screen-reader runtime test is claimed.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
