# 13-step TEI / Comparatio Alignment Sequence

Continued 2026-12-20. Architecture preserved.

## Status

| Step | Description | Status | Notes |
|------|-------------|--------|-------|
| 1 | Extract all 61 existing TEI regions into a searchable alignment index | COMPLETED | Full array restored in local extract; accessible index in docs/data/tei_regions_alignment_index.json. |
| 2 | Connect each region to its original institutional facsimile | PARTIAL | graphic_urls present. |
| 3 | Add independent “Open in A” and “Open in B” controls | ADVANCED | Region explorer section added to docs/collation.html. |
| 4 | Implement region highlighting using normalized image coordinates | ADVANCED | Overlay highlight using ulx/uly/lrx/lry in explorer. |
| 5 | Add persistent links identifying manuscript, canvas and region | ADVANCED | Hash links #region=ID supported. |
| 6 | Connect all 361 apparatus readings to their recorded witness associations | COMPLETED | |
| 7 | Resolve the seven Emmerich witness shelfmarks against institutional catalogues | COMPLETED | |
| 8 | Acquire additional available IIIF manifests for those witnesses | PARTIAL | |
| 9 | Resolve manuscript foliation against actual canvas identifiers | PENDING | |
| 10 | Extend individual variant-to-folio alignment wherever documentary evidence permits | PENDING | |
| 11 | Add searchable Latin transcriptions and comparative textual highlighting | PARTIAL | |
| 12 | Export interoperable TEI, IIIF Web Annotations and research observations | ADVANCED | |
| 13 | Reevaluate the resulting instrument, test its integrations and implement the highest-value remaining improvement | IN PROGRESS | Region explorer committed. |

TEI data and Comparatio reader core remain intact. Region explorer is additive.
