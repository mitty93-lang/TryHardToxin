# Landing Page Contrast Check v0.1.0

Check ten named text and background pairs in the project's public documentation palette before changing its colors.

Run `python -B docs/landing-page-contrast/v0.1.0/check.py site/index.html` from the repository or extracted bundle. The tool uses the [WCAG 2.2 contrast minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) of 4.5:1 for each pair. The published palette passed all ten; the lowest was the status label at 5.7618:1. Exit 1 signals a below-threshold pair and exit 2 signals an unreadable palette. This is a fixed-palette check, not a rendered accessibility audit. It includes no Android software.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
