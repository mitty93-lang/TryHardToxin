# Clean Host Qualification v0.1.0

**In plain language.** Run local source qualification without leaving compiled Python cache files inside the source folder. Host tests and compilation still run, and qualification evidence is still written where you specify.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.

```sh
python -B tools/qualification.py --out ../host-evidence
python -B tools/source_integrity.py --strict-tree
```

Use an output directory outside the source folder when you want the extracted source to remain strict-tree clean. Bytecode uses a new temporary directory that is removed as the host run ends. This does not run Android devices or build an APK.
