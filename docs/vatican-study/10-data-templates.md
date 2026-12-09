# Data and review templates
These examples are empty structures, not observed readings.

## Witness observation (CSV)
source_id,folio_or_page,viewer_image_id,line_start,line_end,transcriber,date_utc,diplomatic,expanded,normalized,confidence,rights,notes

## Variant (CSV)
variant_id,work_id,edition_anchor,lemma,witness_id,reading,variant_type,source_observation_id,certainty,editorial_note

## Historical claim (CSV)
claim_id,statement,chronological_scope,evidence_class,source_ids,locator,reasoning,alternative_explanation,status,review_note

## Brotherhood entry (CSV)
entry_id,archive_shelfmark,folio,date_as_written,date_normalized,name_as_written,place_as_written,role,transcription_status,permission,notes

## TEI P5 skeleton
```xml
<TEI xmlns="http://www.tei-c.org/ns/1.0">
 <teiHeader><fileDesc><titleStmt><title>Passio minor: witness collation template</title></titleStmt><publicationStmt><p>Unpopulated research template</p></publicationStmt><sourceDesc><listWit><witness xml:id="MIN-V">Vienna, ÖNB Cod. 552</witness><witness xml:id="MIN-G">St Gallen Cod. Sang. 566</witness></listWit></sourceDesc></fileDesc></teiHeader>
 <text><body><p xml:id="sample"><!-- Populate only after inspection; use pb/lb, choice/abbr/expan, unclear/gap and app/lem/rdg as appropriate. --></p></body></text>
</TEI>
```
Validate final TEI against a pinned appropriate schema; template not schema-validated here. Use XML IDs and references to source observations, preserve lacunae and multiple readings.

## Receipt example
```json
{"source_id":"MIN-V","locator":null,"retrieved_at":null,"sha256":null,"rights_status":"pending","inspection_status":"not_inspected"}
```
Null is not zero or verified. Hash only actual bytes, keep private assets private. Log transformation command, software version, input/output digest and date. A claim can remain unresolved without blocking unrelated work.
