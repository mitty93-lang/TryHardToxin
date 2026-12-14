# Landing Page Link Check v0.1.0

Before publishing a revised landing page, run this offline check against the repository root:

```sh
python -B docs/landing-page-link-check/v0.1.0/check.py .
```

It checks local anchor links, images, and file references, and rejects links outside the chosen repository. The current landing page passed all seven local references; three external links were counted without contacting them. The portable bundle includes a fixture test. This is maintenance software for the public documentation, not an Android package.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
