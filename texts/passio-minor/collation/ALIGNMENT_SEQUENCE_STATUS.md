# 13-step TEI / Comparatio Alignment Sequence

Continued 2026-12-20. Existing architecture preserved. Exact region alignments distinct from manuscript-level associations.

## Status

| Step | Description | Status | Notes |
|------|-------------|--------|-------|
| 1 | Extract all 61 existing TEI regions into a searchable alignment index | COMPLETED | Index at texts/passio-minor/collation/data/tei_regions_alignment_index.json. |
| 2 | Connect each region to its original institutional facsimile | PARTIAL | graphic_urls in index; Sg/M1 IIIF in witnesses.json. |
| 3 | Add independent “Open in A” and “Open in B” controls | READY | Data in index; UI extension to collation.html pending. |
| 4 | Implement region highlighting using normalized image coordinates | READY | Coordinates present; overlay logic next. |
| 5 | Add persistent links identifying manuscript, canvas and region | READY | Template: surface + zone id. |
| 6 | Connect all 361 apparatus readings to their recorded witness associations | COMPLETED | variants.json + TEI. |
| 7 | Resolve the seven Emmerich witness shelfmarks against institutional catalogues | COMPLETED | witnesses.json + listWit. |
| 8 | Acquire additional available IIIF manifests for those witnesses | PARTIAL | Sg, M1 present. |
| 9 | Resolve manuscript foliation against actual canvas identifiers | PENDING | Requires canvas enumeration. |
| 10 | Extend individual variant-to-folio alignment wherever documentary evidence permits | PENDING | Depends on 9. |
| 11 | Add searchable Latin transcriptions and comparative textual highlighting | PARTIAL | Existing reader search + reading text. |
| 12 | Export interoperable TEI, IIIF Web Annotations and research observations | ADVANCED | Seed at data/regions_web_annotations.json. |
| 13 | Reevaluate the resulting instrument, test its integrations and implement the highest-value remaining improvement | IN PROGRESS | Highest-value: region overlay + Open controls in existing collation.html. |

TEI data and Comparatio reader remain intact.
