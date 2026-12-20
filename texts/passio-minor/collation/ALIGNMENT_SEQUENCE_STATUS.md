# 13-step TEI / Comparatio Alignment Sequence

Executed 2026-12-20 against the existing Kiliani infrastructure.
Preserves architecture. Exact region alignments (TEI zones) distinguished from manuscript-level associations (listWit / witnesses.json).

## Status

| Step | Description | Status | Notes |
|------|-------------|--------|-------|
| 1 | Extract all 61 existing TEI regions into a searchable alignment index | COMPLETED | Index at texts/passio-minor/collation/data/tei_regions_alignment_index.json (61 zones from apparatus_tei.xml facsimile). |
| 2 | Connect each region to its original institutional facsimile | PARTIAL | graphic_url present for Vatican surfaces; Emmerich witnesses Sg and M1 already have IIIF manifests in witnesses.json. |
| 3 | Add independent “Open in A” and “Open in B” controls | NOT STARTED | Requires UI extension to collation.html / reader; data ready. |
| 4 | Implement region highlighting using normalized image coordinates | NOT STARTED | Coordinates (ulx/uly/lrx/lry) in index; ready for canvas overlay. |
| 5 | Add persistent links identifying manuscript, canvas and region | NOT STARTED | Template constructible from surface + zone id. |
| 6 | Connect all 361 apparatus readings to their recorded witness associations | COMPLETED | Already present in data/variants.json and TEI <app>/<rdg wit=...>. |
| 7 | Resolve the seven Emmerich witness shelfmarks against institutional catalogues | COMPLETED | Shelfmarks, loci, repositories in witnesses.json and listWit. |
| 8 | Acquire additional available IIIF manifests for those witnesses | PARTIAL | Sg and M1 present; V, M2, Ad, W, P remain null (libraries may serve them). |
| 9 | Resolve manuscript foliation against actual canvas identifiers | NOT STARTED | Requires IIIF canvas enumeration per manifest. |
| 10 | Extend individual variant-to-folio alignment wherever documentary evidence permits | NOT STARTED | Depends on 9. |
| 11 | Add searchable Latin transcriptions and comparative textual highlighting | PARTIAL | Search already in collation.html; transcriptions in reading-text-la-en.md. |
| 12 | Export interoperable TEI, IIIF Web Annotations and research observations | PARTIAL | TEI exists; Web Annotation export not yet generated. |
| 13 | Reevaluate the resulting instrument, test its integrations and implement the highest-value remaining improvement | PENDING | Highest-value next: full IIIF canvas mapping + region overlay in the existing reader. |

The previously retrieved TEI data and committed Comparatio reader (docs/collation.html) remain intact.
