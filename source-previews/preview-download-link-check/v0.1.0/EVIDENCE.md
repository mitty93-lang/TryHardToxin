# Preview Download Link Check qualification

At prior main a78c14f7bdd604ba688f182c4cbeab9f56b5394a the checker matched 21 receipts and found that the Android Qualification Run Binding README row omitted links to its existing receipt and evidence. That row now links the unchanged evidence and receipt while preserving its exact archive URL, and the same checker matches all 22 prior supported entries. Six CLI regressions exercise exact links, mutable archive revision, changed evidence, duplicate rows, wrong current link and unlisted receipts.
