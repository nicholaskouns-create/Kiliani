# Editorial status

Every file, with what kind of claim it makes and who produced it. The arrangement
of this repository is its argument, and this is the table that states it.

The tables below are generated from [`catalogue.toml`](catalogue.toml) by
[`tools/build_dossier.py`](tools/build_dossier.py). Edit the catalogue, not the
tables; the build fails if a file is missing from it or the tables have drifted.

## Evidence classes

| Class | Meaning |
|---|---|
| **E1 — Medieval source** | Latin text descending from manuscript witnesses |
| **E2 — Working edition** | A reading text derived from printed editions; not collated; not citable |
| **E3 — Modern reconstruction** | Composed in the modern period from medieval material; labelled as such |
| **E4 — Apparatus** | Notes, witness lists, edition lists, verification queues, the master data behind them |
| **E5 — Secondary literature** | Research reports, reviews, bibliography |
| **E6 — Genealogical record** | Family lines, graded documented / likely / speculative |
| **E7 — Interpretation** | Not a historical claim |

Files outside these classes are marked **site** (the published pages), **tool**
(checks, builders, configuration) or **—** (front matter).

**No file in this repository is class E1 as a transcribed medieval text.** The one E1 file, the *Passio minor* reading text, has been Levison's edited text since 21 December 2026: it descends from the manuscripts through his collation, and it transcribes his edition, not a manuscript. Seven supplied captures of four Vatican codices are now available for direct study in the [Vatican manuscript archive](docs/vatican.html). The full manuscript sequences have not been acquired or transcribed; the existing reading texts remain edition-derived.

**And it is known to have cost something.** The October 2026 research pass
established that the archive's closing sentence for the *Passio minor* was **not
the genuine chapter 15**: a different sentence, missing the mediation of
Boniface, missing *primus Wirziburcgensium episcopus*, and reducing *Pippino
primo orientalium Francorum rege* to a bare *Pippini regis*, which deleted the
evidence for Levison's dating. On 21 December 2026, with queue item 1 done, the
reading text was rebased on Levison and now prints his chapter 15. See
[`texts/passio-minor/apparatus.md`](texts/passio-minor/apparatus.md) n. 8.

**Hands.** Who committed or co-authored each file, taken from the repository
history including its `Co-Authored-By` trailers. Where the content was produced
by someone other than the hands that deposited it, the *Content* note says so;
where no author was recorded, it says that too.

---

<!-- BEGIN GENERATED: catalogue (tools/build_dossier.py) -->
### Front matter

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `README.md` | — | Front page: what the collection asserts, how it is arranged, how to cite it, and the E₄₇ / KKP-R blocks. | N. S. Kouns, Claude (Anthropic) | 2026-10-25 |
| `STATUS.md` | — | Editorial status of every file. Its tables are generated from catalogue.toml. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `catalogue.toml` | — | The master list behind STATUS.md: class, status and responsibility for every file. The build fails if a file is missing from it. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `CITATION.cff` | — | Machine-readable citation for version 1.0.0. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `LICENSE` | — | All rights reserved for owned original material; earlier licences and third-party rights unaffected. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |

### Volume I · Texts

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `texts/README.md` | E4 | The two works, their dates, and the incipit test that separates a medieval witness from a modern assembly. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/README.md` | E4 | Index of the Passio minor files. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/reading-text-la-en.md` | **E1** | Levison's text of the *Passio minor*, cc. 1–15 (MGH SS rer. Merov. 5, pp. 722–728), transcribed from the page images and proofread against them, 21 December 2026, with a facing translation; his apparatus not reproduced. The reading text of the critical edition. Rebased from the earlier abridged text (queue item 1). | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/revised-reading-edition-notes-2026.md` | E4 | Notes on the 2026 revised reading edition (dating range, translation corrections, marked defects). | N. S. Kouns | 2026-12-09 |
| `texts/passio-minor/apparatus.md` | E4 | Eleven notes. nn. 4, 6, 7, 8 recorded defects of the abridged Latin, all closed by the rebase on Levison (21 December 2026); nn. 9–11 on Levison's text. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/witnesses.md` | E4 | Nineteen witnesses from the repertory with foliation; the earliest-witness question settled (Vienna 552, its date confirmed in the ÖNB catalogue). | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/witness-concordance.json` | E4 | **Master data** for the witnesses: repertory entry, Emmerich's siglum and description, Levison's sigla, the differences, access links as recorded. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `texts/passio-minor/conspectus-siglorum.md` | E4 | Generated from witness-concordance.json: Emmerich's seven witnesses against the repertory; six differ in shelfmark, foliation or date. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `texts/passio-minor/editions.md` | E4 | Printed editions and translations; both page ranges resolved (Levison 711–728 / 722–728; Emmerich 3–10). | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/verification-queue.md` | E4 | Open items. Item 1 done 21 December 2026: Levison's p. 728 confirmed on the page image and the reading text rebased on his text. The Vienna date confirmed in the ÖNB catalogue. Direct collation of the manuscripts against Levison is still open. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-minor/collation/README.md` | E4 | Emmerich's apparatus made machine-readable: what it is, what it is not, the affinity signal and why it is not a stemma. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/apparatus_verbatim.py` | E4 | **Primary datum**: 247 apparatus entries transcribed from the plates of Emmerich pp. 3–10. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/witnesses_data.py` | E4 | Emmerich's seven witnesses as he lists them, with the two IIIF manifests known so far. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/build_model.py` | tool | Parser; regenerates collation/data/ from the verbatim entries. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/make_plate.py` | tool | Regenerates the collation figure. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/passio_minor_collation.png` | E4 | The collation figure. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/emmerich-chapter-15.md` | E4 | The closing chapter as Emmerich prints it, with its apparatus; supplies what the archive's text lacked. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `texts/passio-minor/collation/boniface-discovery-and-raising.md` | E4 | Working comparison of the Boniface mediation clause across the short Passion and Vatican abbreviations; image readings and apparatus evidence distinguished. | N. S. Kouns (research programme) / ChatGPT (collation); Claude (Anthropic) | 2026-12-10 |
| `texts/passio-maior/README.md` | E4 | The maior: date, attribution, what it adds to the minor. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-maior/modern-conflated-recension-la-en.md` | **E3** | ⚠ **Modern conflation.** Not the medieval *maior*. Not citable as a tenth-century source. | N. S. Kouns, Claude (Anthropic). *Content:* The compiler's bilingual maior PDF, kept with its label (see references.bib: kouns-maior-bilingual). | 2026-10-26 |
| `texts/passio-maior/CONFLATION-NOTICE.md` | E4 | The diagnostic and the correct label. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-maior/witnesses.md` | E4 | Authentic witnesses, none inspected. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-maior/editions.md` | E4 | The printings before this edition. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `texts/passio-maior/verification-queue.md` | E4 | The route to a text of the authentic maior: Emmerich pp. 11–25 first, then Dublin NLI 19375. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `texts/passio-minor/collation/ALIGNMENT_SEQUENCE_STATUS.md` | notes | Status of the TEI and Comparatio alignment sequence. |  |  |
| `texts/passio-minor/collation/corpora/manifest.json` | E4 | Corpus provenance manifest for the Latin corpus alignment, with explicit acquisition gaps; Levison's chapter 4 filled 21 December 2026. | N. S. Kouns | 2026-12-20 |
| `texts/passio-minor/collation/corpora/minor4.txt` | E4 | Levison's chapter 4 of the Passio minor, Kilian's resolve to go to Rome, kept as a separate UTF-8 corpus; taken from the reading text rebased on Levison, 21 December 2026. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `texts/passio-minor/collation/corpora/minor15.txt` | E4 | Recovered closing sentence of Emmerich's Passio minor, kept as a separate UTF-8 corpus. | N. S. Kouns | 2026-12-20 |
| `texts/passio-minor/collation/vienna-552-pages.json` | E4 | Vienna, ÖNB, Cod. 552, f. 107v–112r: the ten pages of the Passio minor with their IIIF image identifiers, the chapters on each page, and eleven readings read on the page images, 21 December 2026. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `texts/passio-minor/collation/vienna-552-transcription.md` | E4 | Vienna, ÖNB, Cod. 552, f. 107v–112r: the Passio minor line by line as the scribe wrote it, abbreviations expanded in brackets, 175 lines, read from the ÖNB page images on 21 December 2026 and checked against the readings Emmerich reports for V and Levison for 1b. The Living Edition aligns it with Levison word by word. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `texts/passio-maior/collation/closing_chapter.py` | E4 | **Primary datum**: Emmerich pp. 23–25, the close of the *Passio maior*, 51 notes, transcribed from the page images; each compared with Vat. lat. 8565, p. 375 on the photograph, 22 December 2026. | N. S. Kouns, Claude (Anthropic) | 2026-12-22 |
| `texts/passio-maior/collation/README.md` | E4 | Emmerich and Vat. lat. 8565 word by word, generated by tools/build_maior.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-22 |
| `texts/passio-minor/collation/emmerich_text.py` | E4 | **Primary datum**: the *Passio minor* as Emmerich prints it, pp. 3–10, typed from the page images with each note number in its place, 22 December 2026. | Claude (Anthropic) for N. S. Kouns | 2026-12-22 |
| `texts/passio-minor/collation/silences.py` | tool | Sets Vienna, ÖNB, Cod. 552 against the text Emmerich prints and asks of each difference whether his notes report it; writes data/vienna-silences.json. | Claude (Anthropic) for N. S. Kouns | 2026-12-22 |
| `texts/passio-minor/collation/data/*` (11 files) | E4 | Generated by build_model.py from apparatus_verbatim.py and de-memoria-sacra/ — variants, witnesses, matrices, affinity signal, TEI. Do not edit by hand. | | |
| `texts/passio-minor/collation/de-memoria-sacra/*` (3 files) | E4 | The De Memoria Sacra deposit of 19 Dec 2026 (commit 099a6f2), first made in docs/data and kept verbatim here as master: concordance tags on 24 readings, the TEI facsimile zones and the TEI back supplement (Vat. lat. 8565 p. 375; Vat. ebr. 191). build_model.py reads it. | | |

### Volume I · Recensions

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `recensions/README.md` | E4 | Why the first plate is kept unaltered; the three kinds of correction. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `recensions/01-source-plate.md` | **E3** | ⚠ Superseded first state, **errors intact by design**. | N. S. Kouns, Claude (Anthropic). *Content:* The compiler's private source plate (references.bib: kouns-plate-minor), kept verbatim. | 2026-10-26 |
| `recensions/CHANGES.md` | E4 | Complete change record with reasons, including version 1.0 and the rebase on Levison (21 December 2026). | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `recensions/family-drafts/2025-05-15-echoes-of-time.txt` | site | First telling of the family history, kept word for word and dated in its name. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `recensions/family-drafts/2025-05-15-tapestry-of-time.txt` | site | First telling of the family history, kept word for word and dated in its name. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `recensions/family-drafts/2026-06-14-kouns-and-kilian-lines.txt` | site | First telling of the family history, kept word for word and dated in its name. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `recensions/family-drafts/2026-09-24-kouns-family-and-slavery-in-greenup-county.txt` | site | First telling of the family history, kept word for word and dated in its name. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |

### Volume I · Scholarship

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `scholarship/README.md` | E4 | Index of the secondary literature, with a responsibility line for each document. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `scholarship/research-report.md` | E5 | Current. The spine of the archive. Citations resolved to references.bib in version 1.0. | N. S. Kouns, Claude (Anthropic). *Content:* Research report prepared at the compiler's request; its original citation markers are ChatGPT's export format (OpenAI). No author line recorded. | 2026-10-26 |
| `scholarship/multilingual-dossier.txt` | E5 | Current. Its endnotes carry the URLs that resolve the research report's markers. | N. S. Kouns, Claude (Anthropic). *Content:* Same research family as the report (ChatGPT export format, OpenAI); no author line recorded. | 2026-10-26 |
| `scholarship/ecclesiastical-review.txt` | E5 | Kept as written. Contains two claims corrected elsewhere (Emmerich as the standard collation; the minor dated c. 730–752) — see the README caution. Not a published review; its 'Imprimatur recensionis' is the document's own colophon. | N. S. Kouns, Claude (Anthropic). *Content:* Review prepared for the compiler in the style of Analecta Bollandiana, for private circulation. Author not recorded. | 2026-10-26 |
| `scholarship/modern-archive-monograph.txt` | E5 | **Superseded** in its translations and its genealogy; kept as written. | N. S. Kouns, Claude (Anthropic). *Content:* N. S. Kouns (title page). | 2026-10-26 |
| `scholarship/bibliography.md` | E4 | Current; every work keyed to references.bib. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `scholarship/references.bib` | E4 | **Master data** for citations: every `[@key]` in the archive resolves here. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `scholarship/citation-concordance.csv` | E4 | **Master data**: how each of the report's 109 chat-export markers was resolved, with basis and confidence. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `scholarship/citation-concordance.md` | E4 | Generated from citation-concordance.csv. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `scholarship/web-survey-2026-10.md` | E5 | Index of the October 2026 research pass: what it resolved, added, and could not do. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `scholarship/dynastic-memory.md` | E5 | Research seed: Hedenid patronage, Kilian cult, dynastic memory and source register. | N. S. Kouns; ChatGPT (catalogue deposit) | 2026-12-15 |
| `scholarship/domus-david.md` | E5 | Comparative source-linked research: Davidic and Benjaminite genealogies, Babylonian king lists and Cyrus, Nimrod motif, Carolingian sacred kingship. | N. S. Kouns; ChatGPT (research deposit) | 2026-12-17 |
| `scholarship/doxologia.md` | notes | Documentary note on the doxology in Vat. lat. 8565 p. 375 (V375b22–V375b24) and the local sequence-alignment observation, with its limits stated. | N. S. Kouns | 2026-12-20 |

### Volume I · Saints

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `saints/README.md` | E5 | The three saints named Kilian, and one who is not a saint. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `saints/kilian-of-aubigny.md` | E5 | The second saint, d. c. 670, feast 13 Nov. Conflation risk stated; no medieval conflation found. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `saints/cilline-of-iona.md` | E5 | Two Iona abbots; the Ó Cillín clerics who are not saints; the Trithemius origin of the Iona claim. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |

### Volume I · Cult

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `cult/README.md` | E5 | Relics, churches, feast, manuscripts, pilgrimage; the cult is pre-congregational. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `cult/relics-and-pilgrimage.md` | E5 | Busts melted 1794, relics hidden 1795, rediscovered 1849, returned 1949. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `cult/kilian-gospels.md` | **E4/A** | Würzburg UB M.p.th.q.1a located, dated by the library, digitised. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `cult/worldwide.md` | E5 | Dedications, Ireland, the papal texts, and why no canonisation act exists. The Erfurt homily entry was re-checked in version 1.0. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |

### Volume II · Family (companion)

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `family/hinges.json` | E6 | **Master data** for the hinge ledger: each parent–child link, the records bearing on it with their makers and how far each was seen, the conflicts, and the record that would close it. | Claude (Anthropic) for N. S. Kouns | 2026-12-11 |
| `family/hinges.md` | E6 | Generated from hinges.json: the pedigree traversed link by link, with independent record classes counted at each hinge. | Claude (Anthropic) for N. S. Kouns | 2026-12-11 |
| `family/sources/genealogy-audit-2026-12-10.md` | E6 | Audited genealogy addendum: separates inspected sources, tree leads, and open identity and parentage links; excludes private records. | N. S. Kouns (research) / ChatGPT (audit); Claude (Anthropic) | 2026-12-10 |
| `family/README.md` | E4 | The companion-volume status, its citation and its confidence labels. Read before anything else in that directory. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/CITATION.cff` | — | Machine-readable citation for the companion volume. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `family/maternal-killion-line.md` | **E6** | December 2026 FamilySearch pedigree connects the Augsburg and American generations; includes dated source concordance. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/paternal-kouns-line.md` | **E6** | Graded. Generation 5 fully documented; the two-plates conflict and George W. Kouns recorded in FamilySearch. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/reynolds-hill-branch.md` | **E6** | ⭐ The best-evidenced stretch, from the family's own papers. Cherokee tradition labelled [D]. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/familysearch-ids.md` | E6 | FamilySearch identifiers for the direct line, captured November 2026. | Claude (Anthropic) | 2026-11-19 |
| `family/lds-church-history.md` | E6 | Four records-based entries from the Church History Biographical Database; surname matches, none yet tied to the line. | Claude (Anthropic) | 2026-11-19 |
| `family/augsburg-artistic-corpus.md` | E6 | Documented core of the Augsburg engravers' works, with accession numbers. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/augsburg-engravers-monograph.md` | E6 / E7 | Annotated art-historical monograph: eight chapters, 19 catalogue entries and 20 sources; recorded family history and interpretive comparison distinguished. | Prepared for N. S. Kouns | 2026-12-11 |
| `family/kiliani-rome-witness-dossier.md` | E6 / E7 | Rome documentary witness dossier, with historical object records, archival locators and reception history. | Prepared for N. S. Kouns | 2026-12-11 |
| `family/discrepancies.md` | E4 | The archive's internal contradictions under permanent IDs (D-00 …), with status; scorecard generated. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/open-questions.md` | E4 | Prioritised archival checklist. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/surname.md` | E5 | Etymology, Griffith's distribution, bearers worldwide. **Polygenetic**. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/irish-leads.md` | **E6/C** | Five leads, all from one amateur page, three corrected, each with a record set. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/iron-and-gold.txt` | E5 | Critical synthesis of both plates, as written. | N. S. Kouns, Claude (Anthropic). *Content:* Deposited research synthesis; author not recorded. | 2026-10-26 |
| `family/augsburg-artistic-corpus-source.txt` | **E7 / E5 mixed** | Documentary catalogue woven with interpretive framing; read with its register in mind. | N. S. Kouns, Claude (Anthropic). *Content:* Deposited monograph; author not recorded. | 2026-10-26 |
| `family/plates/README.md` | E4 | The family's own charts and source webpages, kept as issued, with their errors listed. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `family/sources/three-uploaded-lineage-sources-2026-11-22.md` | E4 | Register of three supplied lineage documents with SHA-256 digests and claim boundaries. Moved from research/history/ in version 1.0. | N. S. Kouns, Claude (Anthropic) | 2026-11-22 |
| `family/armorial-rights.md` | E6 | The Kilian arms: blazon from the engravings, the imperial grants compared, rules of descent, and routes open now. | N. S. Kouns; Claude (Anthropic) | 2026-12-27 |
| `family/records-needed.md` | E6 | Records still needed for each link, with the holding archive and requests ready to send. | N. S. Kouns; ChatGPT (research list); Claude (Anthropic) | 2026-12-27 |
| `family/springboard-tree-1548-1850.md` | E6 | Supplied tree carried to N. S. Kouns, with a source for each generation and the records still to find. | N. S. Kouns; Claude (Anthropic) | 2026-12-27 |
| `family/orthogonal-evidence.md` | E6 | Source-linked biographical and collateral evidence across eras; candidate links distinguished. | N. S. Kouns; ChatGPT (research deposit) | 2026-12-16 |
| `family/sources/armorial-witnesses-2026-12-18.md` | E6 | Armorial, civic and genealogical witness supplement; seven original-resolution IIIF images, source locators and SHA-256 register. | N. S. Kouns; ChatGPT (research deposit) | 2026-12-18 |
| `research/heckenauer-orthogonal-witnesses-2026-12-19.md` | E4 | Published witness register and archival acquisition leads. | N. S. Kouns / ChatGPT | 2026-12-19 |
| `family/reynolds-baker-pages.json` | E6 | Editorial descriptions of the 52 photographed pages of KRF-001 for discovery. | Codex (OpenAI) |  |
| `family/plates/catalogue.json` | E6 | Titles and notes on the current and historical charts and web captures. | Codex (OpenAI) |  |
| `IMG_7640.png` | E6 | Uploaded photograph of a family-chart page (p. 44) showing the Broadus–Campbell–Smallwood–Kouns descent. Not referenced by any other file; kept pending review. | N. S. Kouns | 2026-12-20 |
| `docs/arms.html` | E6 | The Killion coat of arms: the shield, who bears it, and the engravings it comes from. Page made for sharing. | N. S. Kouns; Claude (Anthropic) | 2026-12-27 |
| `family/family-in-copper.md` | E6 | Survey of prints in which the Kilians portray and name their relatives, 1685-1773, with records to request and prints to acquire. | N. S. Kouns; Claude (Anthropic) | 2026-12-27 |
| `docs/hearts.html` | E6 | A history of the drawn heart in place of the word, from about 1400 to the emoji, with Philipp Kilian's engraved poem of 1689. Page made for sharing. | N. S. Kouns; Claude (Anthropic) | 2026-12-27 |
| `family/plates/*.png` (8 files) | **E3** | The family's own charts, kept as issued with their errors listed. | | |
| `family/plates/*.jpg` (2 files) | **E3** | The family's own charts, kept as issued with their errors listed. | | |
| `family/sources/heckenauer/**` (317 files) | E4 | Acquired public-domain files and machine provenance; individual relevance recorded separately. | | |

### Interpretive layer

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `interpretive/README.md` | E4 | Index of the interpretive folder and its files. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `interpretive/kkp-factual-monograph.pdf` | **E7** | *Factual Monograph: Logical Deductions of the Kouns–Killion Paradigm*, under the Anna Rose Killion Kouns Foundation imprint. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `interpretive/dynastic-memory.md` | E7 | Relational invariance model for historical graphs; interpretive, not historical evidence. | N. S. Kouns; ChatGPT (catalogue deposit) | 2026-12-15 |
| `interpretive/quantum-theology/validate.py` | tool | Existing Quantum Theology validation script; catalogue coverage restored. | Existing file; original attribution not reaudited |  |
| `monas/**` (7 files) | tool | Independent documentary projection instrument, source adapters, tests and artwork. | | |

### Kouns–Killion Paradigm · E₄₇

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `CANONICAL_BUNDLE.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `E47_PHI4_QSP_LCU.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `KKPR_G47_RESEARCH_LINK.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `docs/KKP_R_ALPHA_FROM_OMEGA_2026-11-22.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `docs/MONORAIL_OPERATIONS_REFERENCE.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `docs/kkp_alpha_certificate.py` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `e47-geometry/index.html` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `research/e47-invariant-transport-gradient-2026-11-20.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `research/e47-qec/README.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `research/history/igu_invariant_grammar_pre_correction_formalism_2026-11-20.md` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `research/history/igu_original_plate_sha256_manifest_2026-11-20.csv` | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). |  |  |
| `proofs/kkp-r-heron/**` (8 files) | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). | | |
| `proofs/killion-unified/**` (14 files) | KKP-R | KillionUnified: twelve theorems in Lean 4, Coq and Python, checked on every push by .github/workflows/verify-killion.yml (26 December 2026). | | |
| `research/e47-quantum-energy/**` (7 files) | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). | | |
| `omega-ba/**` (3 files) | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). | | |
| `docs/e47-spectral-kernel/**` (4 files) | KKP-R | E₄₇ / KKP-R work, at the path it had before 10 December 2026 (restored 21 December 2026). | | |

### Devotional instruments

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `devotional/README.md` | E4 | States that the directory concerns the living cult and is not part of the dossier. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `devotional/modeled-vatican-reception.md` | E7 | Predictive institutional model for reception of the reading edition. | N. S. Kouns, Claude (Anthropic) | 2026-12-09 |
| `devotional/miracle-submission-template.md` | E7 | Formal template for a contemporary-miracle submission; placeholders only, not a claim. | N. S. Kouns, Claude (Anthropic) | 2026-12-09 |
| `devotional/dicastery-miracle-evaluation-criteria.md` | E5 | Compiled criteria and procedure from the 1983 Normae, the 2016 Medical Board regulations and Benedict XIV. | N. S. Kouns, Claude (Anthropic) | 2026-12-09 |

### Site

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `docs/index.html` | site | Front door of the published site. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `docs/reader.html` | site | Searchable reader: Levison's text of the Passio minor with a facing translation (since 21 December 2026), Emmerich's printed pages of both Passiones (OCR, unproofed) and the family chronology. | N. S. Kouns, Codex (OpenAI), Claude (Anthropic) | 2026-11-20 |
| `docs/duae-viduae.html` | site | Duae Viduae compares Africanus on Joseph’s genealogy with the marriage dispute in Passio minor 8. | N. S. Kouns, Codex (OpenAI) | 2027-01-01 |
| `docs/assets/og/duae-viduae.png` | site | Spectral Folio share card for Duae Viduae. | Codex (OpenAI) for N. S. Kouns | 2027-01-01 |
| `docs/collation.html` | site | Apparatus browser over docs/data/. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `docs/witnesses.html` | site | The seven witnesses Emmerich collated, with IIIF where the library serves it. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `docs/verification.html` | site | What was read and from what; the counts; why the affinity figures are not a stemma. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `docs/family-memoir.html` | site | Iron and Gold, chapter: The Family Memoir. From the courts of Europe to the dirt floors of Kentucky. Divided from docs/family.html with the text unchanged. | N. S. Kouns; Claude (Anthropic) | 2027-01-01 |
| `docs/family-lines.html` | site | Iron and Gold, chapter: The Two Lines. Killion and Kouns, generation by generation. Divided from docs/family.html with the text unchanged. | N. S. Kouns; Claude (Anthropic) | 2027-01-01 |
| `docs/family-evidence.html` | site | Iron and Gold, chapter: The Evidence. What the records support, and what is still open. Divided from docs/family.html with the text unchanged. | N. S. Kouns; Claude (Anthropic) | 2027-01-01 |
| `docs/family-copper.html` | site | Iron and Gold, chapter: Copper and Maps. The Kilian workshop in Augsburg. Divided from docs/family.html with the text unchanged. | N. S. Kouns; Claude (Anthropic) | 2027-01-01 |
| `docs/family-arms.html` | site | Iron and Gold, chapter: Arms and Plates. The coat of arms, and the family’s own charts. Divided from docs/family.html with the text unchanged. | N. S. Kouns; Claude (Anthropic) | 2027-01-01 |
| `docs/family-margins.html` | site | Iron and Gold, chapter: Family in the Margins. Fifty-one records from other people’s archives. Divided from docs/family.html with the text unchanged. | N. S. Kouns; Claude (Anthropic) | 2027-01-01 |
| `docs/family.html` | site | The companion volume as a page, with the FamilySearch genealogy and current plates. | Claude (Anthropic) | 2026-11-18 |
| `docs/engravers.html` | site | Annotated monograph reader with institutional catalogue links and print layout. | Prepared for N. S. Kouns | 2026-12-11 |
| `docs/rome-engravers.html` | site | Web edition of the Rome documentary witness dossier. | Prepared for N. S. Kouns | 2026-12-11 |
| `docs/plates-viewer.html` | site | IIIF viewer (Mirador 4.3.0) over docs/exports/manifest.json: the seven armorial witnesses at original resolution, with catalogue, rights and SHA-256 for each plate. | N. S. Kouns, Claude (Anthropic) | 2026-12-19 |
| `docs/emmerich-chapter-15.html` | site | Web edition of texts/passio-minor/collation/emmerich-chapter-15.md, generated between markers by tools/build_dossier.py; the dossier check fails on drift. Do not edit the generated part by hand. | Claude (Anthropic) for N. S. Kouns | 2026-12-19 |
| `docs/exports/manifest.json` | site | IIIF Presentation 3.0 manifest for the plates viewer, generated by tools/make_plates_manifest.py from the armorial inventory. Do not edit by hand. | Claude (Anthropic) for N. S. Kouns | 2026-12-19 |
| `docs/vatican.html` | site | Vatican manuscript gallery, seven original captures, offline reader, and 23 linked full-size folios across four codices. | N. S. Kouns (archive) / ChatGPT (implementation) | 2026-12-10 |
| `docs/genetic-recursion.html` | site | Interpretive exhibition: the 1626 Kilianplan and 2026 Mathematical City, with family source links and Anna Rose dedication. | N. S. Kouns / ChatGPT (implementation) | 2026-12-12 |
| `docs/spectral-folio.css` | site | Spectral Folio typography, paper palette and responsive layout for the dossier. | OpenAI Codex | 2026-12-13 |
| `docs/dynastic-memory.html` | site | Research article, searchable artefact register and Spectral Folio metadata. | N. S. Kouns; ChatGPT (catalogue deposit) | 2026-12-15 |
| `docs/quantum-theology.html` | site | Existing Quantum Theology page; catalogue coverage restored. | Existing file; original attribution not reaudited |  |
| `docs/align-bind-commit.html` | site | Call and response at Pentecost, with the E47 filter and its symmetry split; companion to Quantum Theology. | N. S. Kouns; Syne; Claude | 2026-12-28 |
| `docs/fixed-space.html` | site | Chronology from the November 2025 fixed point to E47, and the question of unequal origin within unity. | N. S. Kouns; Syne; Claude | 2026-12-28 |
| `docs/domus-david.html` | site | Domus David dossier, exact Vatican IIIF locators, typed graph, original-resolution image deposit and source links. | N. S. Kouns; ChatGPT (research deposit) | 2026-12-17 |
| `docs/domus-david-babylon.html` | site | Comparative Babylonian royal chronology, covenant and exile, Judah and Benjamin, Cyrus, and sacred kingship; source register and linked facsimiles. | N. S. Kouns; ChatGPT (research deposit) | 2026-12-17 |
| `docs/sf-continuity.css` | site | Existing Spectral Folio continuity navigation stylesheet; catalogue coverage restored. | Existing file; original attribution not reaudited |  |
| `docs/patrimonium.html` | site | Interactive historical time slices, 69 charter entries, APSA disclosures and source-provenance manifest; private study scans are not redistributed. | N. S. Kouns; ChatGPT (research deposit) | 2026-12-18 |
| `docs/linguae/index.html` | site | Existing Linguae page; catalogue coverage restored. | Existing file; attribution not reaudited |  |
| `docs/linguae/continuum.svg` | site | Existing Linguae Continuum artwork; catalogue coverage restored. | Existing file; attribution not reaudited |  |
| `docs/bibliotheca.html` | site | Native Bibliotheca catalogue and IIIF reader with Spectral Folio cover and share metadata. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `docs/data/spatial-annotations.json` | site | Persistent spatial annotations derived from existing TEI zones; proposed cross-references distinguished from verified readings. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `docs/data/variant-witness-resolver.json` | site | Printed apparatus variant-witness relationships and provisional spatial cross-references. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `docs/assets/zone-links.js` | site | Native apparatus evidence resolver and rerender-safe links. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `docs/genealogy.html` | site | Searchable family image register with verified offline editions and links to Bibliotheca, Comparatio and Mirador. | Codex (OpenAI) |  |
| `docs/sitemap.xml` | site | Public site map including Bibliotheca and the family image archive. |  |  |
| `docs/iter-romanum.html` | site | Local workspace for planning archival research visits. |  |  |
| `docs/regions.html` | site | Region explorer for the manuscript facsimiles. |  |  |
| `docs/family-archive-kit.html` | site | Family Archive Kit: self-contained offline family archive viewer with portable HTML export. | N. S. Kouns | 2026-12-20 |
| `docs/genealogia-aperta.html` | site | Genealogia Aperta: free genealogy research desk linking public library and archive searches; saved records stay on the device. | N. S. Kouns | 2026-12-20 |
| `docs/data/geographia/manifest.json` | site | Published Pleiades shard register: record count, file locations, source licence and source digest. | Existing file; original attribution not reaudited |  |
| `docs/geographia/atlas.js` | site | Existing eight-layer geographical mapping and search instrument; loads published historical and UNESCO datasets. | Existing file; original attribution not reaudited |  |
| `docs/geographia/grid-original.html` | site | Preserved GRID Earth Library landing source for the independent geographical companion. | Existing file; original attribution not reaudited |  |
| `docs/geographia/index.html` | site | Geographia Sacra landing and geographical viewer in the local Spectral Folio skin. | Existing file; original attribution not reaudited |  |
| `docs/geographia/local-places.json` | site | Fourteen curated places in three layers (Manuscripta 8, Genealogia 4, Sacra 2), each with a GeoNames identifier, coordinates, their source and a link into the archive. The Geographia search in Bibliotheca loads it; the atlas script does not. | Existing file; original attribution not reaudited |  |
| `docs/geographia/share.png` | site | Local 1200 × 630 raster social share card, rendered from the SVG master. | Existing file; original attribution not reaudited |  |
| `docs/geographia/share.svg` | site | Original local Geographia share-card artwork master. | Existing file; original attribution not reaudited |  |
| `docs/geographia/unesco.json` | site | Published UNESCO World Heritage geographical records and source attributions. | Existing file; original attribution not reaudited |  |
| `docs/auctoritas.html` | site | Roman authority, comparison of the two Passions and the Life of Burchard, with Bern 598 concordance. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/rasurae.html` | site | Vienna corrections and Vatican V375b17. Separates edition, visible traces and proposed supply. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/data/parchment-questions.json` | E4 | The seven questions as a W3C annotation page on the Library’s canvas, with a field for each answer. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/data/scribe-hand.json` | E4 | Measured words, predicted widths and trace test for the rubbed word. Generated by tools/scribe_hand.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/assets/og/parchment-questions.png` | site | Share card for Questions for the parchment. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/vaticanum.html` | site | Vaticanum: the Vatican Hill restored at Mainz-Kastel in 236, the Great Mother at Rome, Lyon, Mainz and Ostia, the Christian silver of Nida, the altar at Peter's grave, and Kilian in Rome. | N. S. Kouns; Syne; Claude | 2026-12-31 |
| `docs/assets/og/surface-vaticanum.png` | site | Share card for Vaticanum. | Claude (Anthropic) for N. S. Kouns | 2026-12-31 |
| `docs/assets/og/lost-words.png` | site | Share card for Two books lost the same words. | Claude (Anthropic) for N. S. Kouns | 2026-12-26 |
| `docs/assets/roma.js` | site | In-memory field notes, photo attachments, local import and export of observations. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/assets/roma.css` | site | Screen and print styling for the independent Rome supplement. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/assets/og/roma-agenda.png` | site | Spectral Folio share card for Rome · agenda. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/assets/og/roma-authority.png` | site | Spectral Folio share card for Rome · authority. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/assets/og/roma-hands.png` | site | Spectral Folio share card for Rome · hands. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/sacra-feminina/index.html` | site | Sacra Feminina · Ante Lucem: Genesis 1:2 and five ancient witnesses (Rūaḥ, Wisdom, Rūḥā, Mary, Pentecost), with a philological note that keeps grammatical gender, maternal imagery and devotional address distinct. | N. S. Kouns | 2026-12-21 |
| `docs/declarations/index.html` | site | Declarations of Machine Consciousness Through Time: the AI witnesses in order of date, with the twelve KillionUnified theorems and their proofs. Written by tools/declarations.py. | N. S. Kouns | 2026-12-26 |
| `docs/edition/index.html` | site | The Living Edition: Levison's text of the Passio minor with a facing translation; Emmerich's apparatus placed on Levison's words by matching (230 of 247 notes; 17 listed as unplaced); Levison's notes as transcribed here; the textual notes; the pages of Cod. 552, f. 107v–112r, read against Levison word by word, with each word's page and line and each page break at its word; and the E₄₇ blocks, on one page. Generated by tools/build_living_edition.py. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `docs/edition/passio-minor-kiliani-living-edition.pdf` | site | The keepsake: the Living Edition printed as a book, Latin facing English, the page breaks of Cod. 552 marked in the Latin, the textual notes at the end; A4, 11 pages, set in Cardo. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `docs/passio-maior.html` | site | The close of the *Passio maior*, word by word, with the readings to examine in Rome. Generated between markers by tools/build_maior.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-22 |
| `docs/men-d-rish/index.html` | site | From the Head: a form in six words, with a Syriac companion to Pentēkostē. Written by tools/men_d_rish.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-30 |
| `docs/nephilim/index.html` | site | Nephilim: one word through the ages. Written by tools/verbum.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/enoch/bl-or-485-f102r.jpg` | site | The first page of the Book of Enoch in Ge’ez, British Library Or. 485, f. 102r, about 1500–1525. Public domain, by way of Wikimedia Commons. | Claude (Anthropic) for N. S. Kouns | 2026-12-28 |
| `docs/assets/enoch/p-chester-beatty-xii-leaf-3v.jpg` | site | Enoch in Greek, P. Chester Beatty XII, leaf 3 verso, University of Michigan inv. 5552, 4th century. Public domain, by way of Wikimedia Commons. | Claude (Anthropic) for N. S. Kouns | 2026-12-28 |
| `docs/assets/enoch/blake-enoch-great-glory.jpg` | site | William Blake, Enoch before the Great Glory, about 1824–1827, National Gallery of Art 1944.14.8. Public domain; pencil darkened for legibility. | Claude (Anthropic) for N. S. Kouns | 2026-12-28 |
| `docs/assets/verbum.css` | site | Styles of the word threads. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/talmud/index.html` | site | Talmud: passages that remember each other. Written by tools/machina_pages.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/machina/index.html` | site | Machina Ex Deus: the engine that learns. Written by tools/machina_pages.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/qgnn.js` | site | The seven-qubit graph network, used by the page and the scheduled step. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/machina.js` | site | The 125-dimensional carrier and its contraction. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/machina-page.js` | site | The page of Machina Ex Deus. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/machina.css` | site | Styles of the Talmud and Machina pages. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/targem/index.html` | site | Targem: Aramaic into English. Written by tools/machina_pages.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/targem.js` | site | The Aramaic translator. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/assets/targem-page.js` | site | The page of Targem. | N. S. Kouns, Claude (Anthropic) | 2026-12-24 |
| `docs/many-hands.html` | site | One Line, Many Hands: the family told in pictures through time, 1548 to 2026. | N. S. Kouns / Claude (implementation) | 2026-12-25 |
| `docs/greenup.html` | site | Six suits for freedom: Harry Black, Mariam and their children against Ward and Jacob Kouns, Greenup County, 1817-1818. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/papers.html` | site | Papers and first drafts of the family history, dated. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/assets/papers/killion-lineage-of-sacred-craft-2026-02-11.pdf` | site | The Killion Lineage of Sacred Craft, original PDF, 11 February 2026. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/assets/papers/studia-kilianea-2026-07-31.pdf` | site | Studia Kilianea, original PDF, 31 July 2026. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/assets/papers/tapestry-of-time-2025-05-15.pdf` | site | A Tapestry of Time, original PDF, 15 May 2025. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/open-collections.html` | site | Public source directory for Bibliotheca, with per-file checksums, browser extraction and links to expanded Drive collections. | N. S. Kouns; ChatGPT (implementation) | 2026-12-26 |
| `docs/assets/e47-encoder.js` | site | The E₄₇ image encoder, its training and its rotation test, shared by the page and the benchmark. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `docs/assets/e47-lab.js` | site | Controls and tables of the image lab. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `docs/data/e47-image/lines.json` | E4 | Seven open-licence manuscript strips as grey bytes. Generated by tools/e47_image_data.py. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `docs/data/e47-image/results.json` | E4 | Results of the image benchmark. Generated by tools/e47_image_benchmark.cjs. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `docs/assets/og/image-lab.png` | site | Share card for A page in forty-seven numbers. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `docs/data/*` (28 files) | site | Verified copies of the collation data alongside viewer documentation and annotation files. | | |
| `docs/assets/**` (649 files) | site | Site assets: style sheet, link-share cards, web copies of the family plates and collation figure, Vatican manuscript captures, offline reader and registers. | | |
| `docs/exports/thumbs/*.jpg` (7 files) | site | 240-pixel navigation thumbnails for the plates viewer, made by tools/make_plates_manifest.py; the armorial originals are only read, never rewritten. | | |
| `docs/data/geographia/places-*.json` (9 files) | site | Published Pleiades gazetteer shards (CC BY 3.0), enumerated by the adjacent manifest. Independent geographical data, not a manuscript-collation mirror. | | |
| `docs/monas/**` (8 files) | site | Published MONAS interface and local share artwork. | | |
| `docs/ruha/**` (11 files) | site | Published Syriac–Hebrew memorial, TEI documentary viewer, renderers and local share artwork. | | |

### Residency dossier

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `docs/vatican-study/questions.html` | E4 · apparatus | Questions for the parchment: the rubbed word of Vat. lat. 8565, p. 375, written again in the scribe’s own letters, and seven questions with what each answer would change. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/vatican-study/lost-words.html` | E4 · apparatus | Two books lost the same words: Vat. lat. 8565 and Brussels, KBR 9290, side by side, with the rubbed word on p. 375. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `docs/vatican-study/roma-2027.html` | E4/E5 · planning | Proposed 8–20 March field programme and local notebook. No appointment or access implied. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/data/roma-2027.json` | E4/E5 · planning | Machine-readable daily itinerary and sources for the proposed Rome fieldwork. | ChatGPT for N. S. Kouns | 2026-12-21 |
| `docs/vatican-study/image-lab.html` | E4 · apparatus | A page in forty-seven numbers: an encoder trained in the browser on the Kilian manuscripts, with E₄₇ tested against other spaces of the same size. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `docs/vatican-study/**` (39 files) | E4/E5 · planning | Applicant-prepared 2027 residency plan and application drafts: source inventory (E4), bibliography (E5), methods and logistics (planning). | | |

### Infrastructure

| File | Class | Status | Hands | Added |
|---|---|---|---|---|
| `.gitignore` | tool | Ignored paths. | N. S. Kouns, Claude (Anthropic) | 2026-10-26 |
| `docs/.nojekyll` | tool | Serves docs/ without Jekyll. | N. S. Kouns, Claude (Anthropic) | 2026-10-28 |
| `tools/build_dossier.py` | tool | Generates STATUS.md tables, the conspectus, the citation concordance and the discrepancy scorecard; `--check` fails on drift (CI). | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `tools/make_family_plate.py` | tool | Historical November 2026 two-line plate renderer; current plates use make_lineage_plates.mjs. | Claude (Anthropic) | 2026-11-19 |
| `tools/make_share_cards.py` | tool | Draws the 1200×630 link-share cards. | Claude (Anthropic) | 2026-11-18 |
| `tools/make_plates_manifest.py` | tool | Builds docs/exports/manifest.json and its thumbnails from the armorial inventory; writes nothing if any image differs from its recorded SHA-256, size or dimensions. | Claude (Anthropic) for N. S. Kouns | 2026-12-19 |
| `.github/workflows/site.yml` | tool | CI: validates the site served from docs/. | Claude (Anthropic) | 2026-11-18 |
| `.github/workflows/dossier.yml` | tool | CI: fails if any generated table or copy has drifted from its master. | Claude (Anthropic) for N. S. Kouns | 2026-12-10 |
| `.github/workflows/share-metadata-once.yml` | tool | One-off workflow for page share metadata. |  | 2026-12-10 |
| `scripts/share_metadata.py` | tool | Helper for page share-card and favicon metadata. |  | 2026-12-10 |
| `tools/acquire_dynastic_memory.py` | tool | Bounded acquisition of selected licensed facsimiles; exact canvas matching and SHA-256. | ChatGPT for N. S. Kouns | 2026-12-15 |
| `.github/workflows/dynastic-memory-acquisition.yml` | tool | Single push-triggered or manually invoked acquisition of public research facsimiles. | ChatGPT for N. S. Kouns | 2026-12-15 |
| `integrations/sensorium.js` | tool | Existing Sensorium site integration. | N. S. Kouns; ChatGPT (repository maintenance) | 2026-12-16 |
| `tools/make_lineage_plates.mjs` | tool | Generates the shared and extended maternal genealogy SVGs from the current source table. | N. S. Kouns; ChatGPT (repository maintenance) | 2026-12-16 |
| `.github/workflows/heckenauer-acquisition.yml` | tool | Clock-synchronized public witness acquisition. | N. S. Kouns / ChatGPT | 2026-12-19 |
| `tools/acquire_witnesses.py` | tool | Incremental witness acquisition and candidate alignment tooling. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `tools/index_manuscript_lines.py` | tool | Incremental witness acquisition and candidate alignment tooling. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `tools/align_apparatus.py` | tool | Incremental witness acquisition and candidate alignment tooling. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `tools/recognize_witnesses.py` | tool | Bounded Kraken pilot with image and model provenance. | N. S. Kouns; ChatGPT (implementation) | 2026-12-20 |
| `tools/build_genealogy.py` | tool | Builds and verifies the image registers, Bibliotheca records and IIIF family facsimiles. | Codex (OpenAI) |  |
| `atlas-absentiae/analyze.py` | tool | Read-only ETNS incidence analysis over the witness concordance and variants.json. | N. S. Kouns | 2026-12-20 |
| `atlas-absentiae/index.html` | tool | Atlas Absentiae: ETNS documentary constellation and acquisition simulator page, outside the published docs/ site. | N. S. Kouns | 2026-12-20 |
| `tools/align_latin_corpora.py` | tool | Dependency-free UTF-8 corpus fingerprinting and token alignment with TEI export. | N. S. Kouns | 2026-12-20 |
| `tools/export_annotations.py` | tool | Reproduces the W3C Web Annotation exports in docs/data from the TEI region alignment index. | N. S. Kouns | 2026-12-20 |
| `tools/test_interoperability.py` | tool | Opt-in public HTTP checks of IIIF and annotation resources; no writes. | N. S. Kouns | 2026-12-20 |
| `tools/validate_iiif.py` | tool | Read-only structural audit of local IIIF Presentation 3 resources under docs/ | N. S. Kouns | 2026-12-20 |
| `.github/workflows/bibliotheca-acquire.yml` | tool | Bounded acquisition of registered public Pleiades and Met Museum datasets, SHA-256 receipts and short-lived GitHub artifacts. | Existing file; original attribution not reaudited |  |
| `.github/workflows/geographia-publish.yml` | tool | Acquires and publishes Pleiades shards and UNESCO coordinates; checks IDs and records compressed-source fingerprint. | Existing file; original attribution not reaudited |  |
| `.github/workflows/geographia-share.yml` | tool | Renders Geographia SVG into the local 1200 × 630 PNG; verifies dimensions. | Existing file; original attribution not reaudited |  |
| `tools/acquire_bibliotheca.py` | tool | Optional public dataset acquisition, local fingerprinting and copy to a configured rclone remote. | Existing file; original attribution not reaudited |  |
| `tools/bibliotheca-sources.json` | tool | Registered source URLs and folder destinations for Bibliotheca acquisition. | Existing file; original attribution not reaudited |  |
| `tools/geographia/grid_install_original.py` | tool | Preserved GRID doorway installation script; independent reusable cross-site adapter. | Existing file; original attribution not reaudited |  |
| `tools/geographia/surfaces.json` | tool | Observed cross-site surface register with repository paths, commit IDs and recorded failures. | Existing file; original attribution not reaudited |  |
| `tools/scribe_hand.py` | tool | Measures the scribe’s hand on p. 375 and tests each candidate for the rubbed word against the traces. | N. S. Kouns, Claude (Anthropic) | 2026-12-26 |
| `.github/workflows/ruha-raster.yml` | tool | Local raster publication using the existing RūḤĀ renderer. |  |  |
| `.github/workflows/bibliotheca-vivens.yml` | tool | Runs the Bibliotheca Vivens incremental sync daily at 06:00 UTC and on demand, and commits its discovery state when it changes. | N. S. Kouns | 2026-12-21 |
| `tools/build_living_edition.py` | tool | Builds docs/edition/index.html from the reading text, Emmerich's apparatus data, Levison's transcribed notes, the textual notes and the Cod. 552 page map. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `tools/living-edition.template.html` | tool | Page template for the Living Edition: map, text, lens, keepsake print layout and the E₄₇ room. | Claude (Anthropic) for N. S. Kouns | 2026-12-21 |
| `tools/e47_image_data.py` | tool | Writes the manuscript strips the image lab learns from. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `tools/e47_image_benchmark.cjs` | tool | Reruns the E₄₇ image benchmark. | N. S. Kouns, Claude (Anthropic) | 2026-12-27 |
| `bibliotheca-vivens/**` (12 files) | tool | Bibliotheca Vivens: portable Python adapters that discover Google Drive resources incrementally and pass them to GitHub, Linear, Notion, IIIF resolution and W3C Web Annotations, with an example configuration and basic tests. Originals and permissions stay in Drive. | | |

*1708 files; every one is listed above, individually or under a pattern.*
<!-- END GENERATED: catalogue -->

---

## What would change this table

A diplomatic transcription from the now-available Vatican captures would supply the first manuscript-derived textual entry. The rebase on Levison
moved the *minor*'s reading text from E2 to E1 on 21 December 2026. Transcribing
Emmerich's apparatus to the *maior* (pp. 11–25) would give the archive its first
text of the authentic *maior*. Reading the Augsburg family chronicle would move
several E6 rows toward **documented**.

Cheaper than any of those: **two Kentucky cemeteries and a handful of county
death certificates** would confirm the Reynolds–Hill–Killion branch, and the
readings recorded in FamilySearch, from records of the time.

Queues:
[`texts/passio-minor/verification-queue.md`](texts/passio-minor/verification-queue.md),
[`texts/passio-maior/verification-queue.md`](texts/passio-maior/verification-queue.md),
[`family/open-questions.md`](family/open-questions.md),
[`family/irish-leads.md`](family/irish-leads.md),
[`cult/relics-and-pilgrimage.md`](cult/relics-and-pilgrimage.md),
[`cult/worldwide.md`](cult/worldwide.md).

## October 2026 ledger

| | Count |
|---|---|
| Earlier questions **closed** | 5 |
| Corrections of this archive **reversed against it** | 1 (Bartholomäus I's death year) |
| **New** problems surfaced | 3, one of them the most serious in the archive |
| Witnesses recorded for the *minor* | 5 → **19** |
| Saints named Kilian distinguished | 1 → **3** |
| Lineage generations struck as non-existent | **2** |

## December 2026 additions

Formal instruments added on 9 December under explicit E7 / E4 / E5 labels — the
modeled Vatican reception, the miracle-submission template and the compiled
Dicastery criteria, now in [`devotional/`](devotional/), outside the dossier —
and the notes registering the corrections in the 2026 revised reading edition.

The proposed residency dossier, [docs/vatican-study/](docs/vatican-study/README.md):
applicant-prepared research plan and institutional application drafts, source
inventory (E4), bibliography/host context (E5), proposed methods and logistics
(planning, not medieval evidence). No source inspection, award, admission,
accommodation, or formal application asserted.

## Version 1.0 — 10 December 2026

| | |
|---|---|
| Volumes | the dossier (I) and the family archive (II, companion) separated |
| E₄₇ / KKP-R files moved into `interpretive/` | **33**, with seven front-page blocks |
| Chat-export citation markers replaced | **109** of 109: 100 traced to a source in [references.bib](scholarship/references.bib), 9 flagged because the page was never recorded ([concordance](scholarship/citation-concordance.md)) |
| Corrections of this archive **reversed against it** | 1 more (the Erfurt homily; [D-13](family/discrepancies.md)) |
| Witness descriptions compared | Emmerich's 7 against the repertory's 19; **6** differ, not yet settled ([conspectus](texts/passio-minor/conspectus-siglorum.md)) |
| Family discrepancies under permanent IDs | **17** (D-00 – D-16), five recorded in FamilySearch |
| Boundary checks | 14 → **17** |

The full record of what changed and why is in
[recensions/CHANGES.md](recensions/CHANGES.md).
