# Verification

Replayed the 446,853-byte Preview Catalogue Comparison download at artifact commit b8cea01894a5a867bfb588bcd3fd142b41b990b9 against its independently obtained SHA-256. All 360 source files verified and the archive rebuilt byte-for-byte with zlib 1.4. Regression cases cover stored and DEFLATE archives, metadata-only drift with verified contents, and rejection of a wrong trusted hash.
