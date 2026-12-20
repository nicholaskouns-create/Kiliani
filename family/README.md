# The family

Two lines, iron and gold.

> **Volume II — companion to the dossier, not part of it.** *Iron and Gold* has
> its own subject (genealogy), its own evidence grades (documented / likely /
> speculative) and its own citation. Nothing in it is evidence for anything in
> the critical dossier of the *Passiones* (Volume I), and nothing in Volume I is
> evidence for descent.
>
> Cite as: Kouns, Nicholas Shane. *Iron and Gold: the Killion–Kouns family
> archive.* Companion volume to *Kiliani*, version 1.0.0. 2026.
> https://github.com/nicholaskouns-create/Kiliani/tree/main/family —
> machine-readable in [CITATION.cff](CITATION.cff).

---

## The boundary, stated first

**No descent from Saint Kilian is claimed or claimable.**

No hagiographic source — not the *Passio minor*, not the *Passio maior*, not the
Vatican manuscript, not any papal text — names a wife, a child, a sibling line or
a hereditary estate for Kilian. He is presented throughout as a bishop and
itinerant missionary among clerical companions. The *Passio* records a celibate
cleric.

The shared name is real and it is not nothing. Killena, Chilianus, Kilian,
Killian, Killion is a chain of **onomastic and devotional continuity**: a saint's
name taken up, carried, altered by migration and spelling, and kept. That is a
true thing about this family. It is not descent.

An unbroken maternal line to c. 640 cannot be established from any extant source
before roughly 1200, and nothing here attempts it.

The defensible formulation:

> The later Kilian / Killion family inherited an onomastic and cultural
> association with the cult of Saint Kilian.

The unsupported one:

> The family is genealogically descended from Saint Kilian.

An earlier plate asserted the second, with St Kilian as generation 1 of a
thirteen-generation maternal chain. That assertion is withdrawn. The plate is
kept, dated, in [recensions/](../recensions/), and the withdrawal is recorded in
[CHANGES.md](../recensions/CHANGES.md).

**A modern plate cannot be its own primary evidence.** The earlier lineage
documents cited the plates themselves as the record of the sequence the plates
asserted. That is circular, and naming it here is the point of this directory.

## Confidence labels

Used identically everywhere in this directory.

| Label | Meaning |
|---|---|
| **documented** | anchored in a primary record, or an authoritative museum, library or biographical reference |
| **likely** | consistent derivative reconstruction; the underlying record has not been inspected |
| **speculative** | uncorroborated, or in tension with stronger evidence |

## Family image register

[Browse the archive](https://nicholaskouns-create.github.io/Kiliani/genealogy.html) or use the
[CSV](../docs/assets/family/image-register.csv) and [JSON](../docs/assets/family/image-register.json)
registers. Select a collection or search the descriptions, then save an offline HTML
edition of the results. The browser checks every selected original against its
SHA-256 before including it. Reuse terms remain specific to each item.

| Shelfmark | Images | Scope |
|---|---:|---|
| [KRF-001](../docs/assets/family/reynolds-baker/manifest.json) | 52 | Reynolds–Baker typescript from Anna Rose Killion Kouns’s collection |
| [KRF-002](../docs/assets/family/plates/manifest.json) | 12 | Ten [plates and web captures](plates/README.md) as issued, plus the two current SVG pedigrees |
| [KRF-003](../docs/assets/family/migration/manifest.json) | 4 | Passenger oath and Moravian record reproductions |
| [KRF-004](../docs/exports/manifest.json) | 7 | Augsburg prints, including three impressions of W05 |

KRF-001 is partial. The [inventory](../docs/assets/family/reynolds-baker/inventory.json)
lists gaps, the inserted 33A, inferred labels and the crop on page 45.
The earlier [ten-file bundle](reynolds-hill-branch.md#the-anna-rose-killion-kouns-family-archive)
is documented separately. Search descriptions are editorial aids, not complete
transcriptions. Cite the shelfmark and printed page or item label. The reader uses
one-based positions among available images, so page 33A is canvas 32. The register
maps the original fragment identifiers to distinct IIIF canvas URLs because
Mirador treats fragment-only differences as the same page.

### Rebuilding

From the repository root with Python 3.11+ and Pillow 10+, run
`python3 tools/build_genealogy.py` and then `python3 tools/build_genealogy.py --check`.
Edit [page descriptions](reynolds-baker-pages.json) or the [plate list](plates/catalogue.json)
at source. Migration entries come from K2-7A and K2-7C in the findings register.
For Augsburg changes run `python3 tools/make_plates_manifest.py` first.
Keep the deposited originals and checksum lists intact. The build copies the
original plates verbatim for Pages and makes small navigation thumbnails.
Legacy JPEG previews do not count as separate images. The family catalogue
is independent of the manuscript collation and of private study packages.

## Contents

| File | Holds |
|---|---|
| [maternal-killion-line.md](maternal-killion-line.md) | Killion / Kilian, generation by generation, graded |
| [reynolds-hill-branch.md](reynolds-hill-branch.md) | ⭐ The Kentucky generations — Reynolds, Hill, Killion. The best-evidenced stretch |
| [paternal-kouns-line.md](paternal-kouns-line.md) | Cuntze / Kuntze / Kouns — and ⚠⚠ **two irreconcilable versions of it** |
| [surname.md](surname.md) | The name's origins, distribution and bearers worldwide. **Polygenetic** |
| [irish-leads.md](irish-leads.md) | The five Irish leads, with three corrections and a record set for each |
| [plates/](plates/) | The family's own charts, kept as issued, with their errors listed |
| [augsburg-artistic-corpus.md](augsburg-artistic-corpus.md) | The engravings, maps and portraits, with accession numbers |
| [discrepancies.md](discrepancies.md) | Where the archive's own documents contradict each other |
| [open-questions.md](open-questions.md) | The prioritised archival checklist |
| [10 December genealogy audit](sources/genealogy-audit-2026-12-10.md) | Checked anchors, evidence limits and the records that would close the open links |
| [hinges.md](hinges.md) | Every parent–child link, traversed one at a time: the records behind it, who made them, and the next record to seek. Generated from [hinges.json](hinges.json) |
| [iron-and-gold.txt](iron-and-gold.txt) | The full critical synthesis of both plates, as written |
| [augsburg-artistic-corpus-source.txt](augsburg-artistic-corpus-source.txt) | The artistic monograph as written; note its interpretive register |

## What the evidence supports

**The maternal line is a craft dynasty.** The Augsburg Kilians were goldsmiths
who became one of the best-documented engraving houses of early modern Europe.
Bartholomäus Kilian the Elder, a goldsmith from Silesia, settled at Augsburg;
after his death his widow Maria Pfeiffelmann married the Netherlandish engraver
Dominicus Custos, and the Kilian sons Lucas and Wolfgang trained in that
workshop. The line then runs through a century of portraiture, cartography,
anatomical broadsheets, thesis plates and confessional print. Georg Christoph
Kilian became the family's own chronicler; his manuscript *Kunst und
Ehrengedächtnis des Kilian'schen Geschlechts* survives in the Staats- und
Stadtbibliothek Augsburg. **The family became an archive.** This one did too.

**The paternal line is an ironworking district.** The Cuntze / Kuntze family of
Niederndorf and Oberfischbach in Nassau-Siegen are traceable to around 1500 in a
region economically defined by iron — Niederndorf had an ironworks by at least
1417, and Johannes Kuntze and all his sons belonged to the steelsmiths' and
toolmakers' guild. Joseph Jost Cuntze received permission to emigrate on
31 July 1713 and proved in 1724 that he had arrived in April 1714, with the
Germanna colony recruited for Governor Spotswood's Virginia iron enterprise.

**Gold and iron are therefore not only metaphors.** They name two real regional
craft worlds: Augsburg precious-metal and engraving work, Siegerland ironworking
and toolmaking.

**The convergence is Appalachian, not medieval.** The Killion branch moves into
Tennessee and Kentucky; the Kouns branch through Virginia, Greenbrier, Ohio and
north-eastern Kentucky. The two lines meet in the twentieth century in Kentucky,
in the marriage of **Anna Rose Killion (1931–2015)** and **Donald Ray Kouns
(1932–2003)**, and both charts terminate in the same living person.

The evidentiary density is concentrated in the middle — sixteenth to eighteenth
century craft, print, migration and settlement. The sacred beginning and the
living endpoint belong to the same story, but it is the middle that is proven.

What joins the two lines is not medieval continuity. It is the repeated survival
of technically trained households through confessional upheaval, Atlantic
migration, Appalachian settlement and industrial reorganisation. Skilled hands
carrying technique, memory and names across four centuries.


## Incoming research narratives — November 2026

Three supplied modern lineage/artistic-output narratives are indexed in [the source report](sources/three-uploaded-lineage-sources-2026-11-22.md). They include earlier saint-descent, Clegwallabog, famine-immigration and unverified ancestor-identification claims. Those assertions remain source readings, not changes to this archive's genealogical status.

## Expanded family network — 10 December 2026

The [lateral Augsburg workshop and four-grandparent continuity supplement](sources/genealogy-audit-2026-12-10.md#supplement--lateral-augsburg-workshop-and-four-grandparent-continuity) preserves the supplied Kouns, Unrue/Deboard, Killion and Hill/Reynolds branches, the documented engraver siblings and collateral marriages, the Heckenauer lead, competing dates and the archive retrieval targets. The December 2026 FamilySearch genealogy supplies the family relationships; the supplementary records expand their historical context. The [family web page](../docs/family.html#lateral-workshop) presents the same expanded network.

## Dahn–Alsace genetic reconstruction

[Fourteen generations, 1530–1965](paternal-kouns-line.md#dahnalsace-paternal-reconstruction--11-december-2026) · [web lineage](../docs/family.html#dahn-alsace) · [individual hinges](hinges.md#a1). The public descendant STR comparisons add an independent evidence type to the historic American working pedigree; the two transatlantic/paternity inferences are distinguished from the European compiled family and the earlier Germanna route.


See the [Augsburg pedigree reopening](maternal-killion-line.md#augsburg-pedigree-reopened--11-december-2026): Hans and Ursula are reinstated as published ancestral candidates; Johann Balthasar is the named son in DFA. The Ittlingen join remains open.


[FamilySearch capture supplement](sources/genealogy-audit-2026-12-10.md#familysearch-capture-supplement--11-december-2026): maternal continuity, six additional identifiers, Lanham–Nunn ancestry and Reynolds p. 74; [updated ledger](hinges.md#l1).


[The Kilian Workshop — annotated monograph](augsburg-engravers-monograph.md) · [Web reader](../docs/engravers.html). Eight chapters, 19 annotated works, 20 source references.

## Family genealogy · 12 December 2026

[Four centuries of cartography](../docs/family.html#kilianplan-400) presents the Kouns–Kilian maternal genealogy through Philipp and Johannes, with the Maria Regina Elizabeth research and the 1626 Kilianplan. [FamilySearch](https://www.familysearch.org/en/about/who-provides-it/), sponsored by The Church of Jesus Christ of Latter-day Saints, is the family's designated genealogical authority, alongside historical parish research. [Maternal lineage](maternal-killion-line.md#four-centuries-of-cartography--12-december-2026) · [Documentary source register](hinges.md#12-december-2026--maria-regina-elizabeth-route-k8k9-supplement).


### Connected FamilySearch genealogy · 1429–1965

Fifteen displayed generations, including Nicholas, are now transcribed from the 12 December captures. Wolfgang Kilian is the seventh great-grandfather in this pedigree. [Complete lineage and source register](sources/genealogy-audit-2026-12-10.md#familysearch-connected-pedigree--12-december-2026) · [Illustrated family page](../docs/family.html#kilianplan-400).


## The Anna Rose Killion Kouns Family Archive

*Begun by Anna Rose. Continued by her children, Nicholas and Melanie. Preserved for those who come after us.*

[Memorial and family papers](https://nicholaskouns-create.github.io/Kiliani/family.html#anna-rose-archive) · [Reynolds family source record, original captions and image inventory](reynolds-hill-branch.md#the-anna-rose-killion-kouns-family-archive). Dedicated to the family custodian Anna Rose Killion Kouns (1931–2015), who preserved the collection before her children continued it digitally.


## Linea Familiae

[Narrow family pedigree transcription](maternal-killion-line.md#linea-familiae) · [Illustrated lineage](https://nicholaskouns-create.github.io/Kiliani/family.html#linea-familiae). The narrow shared 1548–1965 spine uses names and non-conflicting dates from the dated captures. Earlier extensions and conflicting co-parent entries are preserved as source readings. [Source concordance](maternal-killion-line.md#source-concordance).


## Family memoir · 13 December 2026

[From the courts of Europe to the dirt floors of Kentucky](reynolds-hill-branch.md#from-the-courts-of-europe-to-the-dirt-floors-of-kentucky) · [Web edition](../docs/family.html#from-courts-to-dirt-floors). For Melanie, in memory of Anna Rose Killion Kouns. Family recollection and historical interpretation, with source links and the existing genealogical evidence grades preserved.


## Revolution in the backcountry · 14 December 2026

[Chapter IV of the memoir](reynolds-hill-branch.md#iv-17751789--revolution-in-the-backcountry) · [Web edition](../docs/family.html#revolution-in-the-backcountry) · [The records, graded](maternal-killion-line.md#revolutionary-generation--14-december-2026). A Michael Killion on a Loyalist pay list of 1781 and his daughter-in-law's rejected pension claim of 1858 (R5918), which says father and son served together; Anna Gertraut's 1789 marriage into the Moravian settlement of Friedland; Abel Lanham's pension statement; and Joseph Gowin's pension file (S35979), whose place in the family waits on D-19. Which side Michael served stays open.

The six FamilySearch captures of the same day are transcribed in the [capture register](sources/genealogy-audit-2026-12-10.md#familysearch-captures--14-december-2026), with four new [identifiers](familysearch-ids.md#supplied-captures--14-december-2026); the dates in them open [D-17 to D-20](discrepancies.md) and add to [K3, K6, K9 and L1](hinges.md).


## The witness · 14 December 2026

[Chapter IX of the memoir](reynolds-hill-branch.md#ix-the-witness) · [Web edition](../docs/family.html#the-witness). The family speaks as one witness and says, at each step back, what kind of evidence it stands on: documented links to 1885, the family's chosen tree to 1689, the Augsburg family across one open seam to 1548, trees alone to 1429, the name to 689, and the work of keeping an honest count to an Uruk III tablet of about 3200–3000 BCE. It quotes Nicholas's poems from *Songs From The Ruins*, tells the story of his friend Lonnie Lane from the newspaper clipping now in the [capture register](sources/genealogy-audit-2026-12-10.md#newspaper-clipping--supplied-14-december-2026), and records how this archive checks itself. Testimony and verse; it changes no grade, and the clipping adds a newspaper witness at [P1](hinges.md#p1).

## Family in the margins

[Orthogonal historical evidence](orthogonal-evidence.md) · [Searchable family page](../docs/family.html#orthogonal-evidence). Source-linked encounters with named relatives across art history, music, civil records, migration, church and newspaper material. Retains recorded relationships and source-access distinctions.


## Armorial witnesses · 18 December 2026

[Original-resolution scan gallery](../docs/family.html#armorial-witnesses) · [Source dossier](sources/armorial-witnesses-2026-12-18.md) · [SHA-256 image manifest](../docs/assets/family/armorial/manifest.json). Seven archival JPEGs, nine additional orthogonal source records and the linked HAB armorial catalogue sweep. Existing genealogical charts remain unchanged.
