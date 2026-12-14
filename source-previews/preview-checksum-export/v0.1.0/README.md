# Preview Checksum Export v0.1.0

Use this to verify a copied set of TryHardToxin source previews without GitHub access. The tool checks a catalogue against its independently trusted source-manifest hash and exports one standard SHA-256 checksum row per verified modern ZIP. Copy that output and the ZIPs to the destination, keeping their relative paths.

```sh
python tools/export_source_preview_checksums.py . --expect-manifest-sha256 HASH > preview-checksums.txt
sha256sum -c preview-checksums.txt
```

Replace HASH with the independently trusted SHA-256 of SOURCE-SHA256.json. Run checksum verification from the directory containing the copied source-previews folder. A rejected export returns exit 2 and no checksum records; generate the export only from a trusted checkout. Legacy releases are excluded; this does not qualify production APKs.

Created by Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC. MIT.
